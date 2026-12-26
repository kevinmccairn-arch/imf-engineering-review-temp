"""python round87_88_check.py PATH_TO_EXETASIS_CHECKOUT (NumPy required)."""
from pathlib import Path
import contextlib, hashlib, io, json, math, subprocess, sys, time
from typing import Optional, Set, Any, Dict, List, Tuple
import numpy as np

def git(*args):
    return subprocess.check_output(["git","-C",sys.argv[1],*args])

def run(code, name):
    env = dict(globals())
    exec(code, env)
    with contextlib.redirect_stdout(io.StringIO()):
        return env[name]()
def check(a,b):
    if isinstance(b, dict):
        assert a.keys()==b.keys()
        for k in b:
            check(a[k],b[k])
    elif isinstance(b,list):
        assert len(a)==len(b)
        for x,y in zip(a,b):
            check(x,y)
    elif isinstance(b,float):
        np.testing.assert_allclose(a,b,atol=1e-6,rtol=1e-5)
    else:
        assert a==b


def edit(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)


import types
import unittest, tracemalloc, threading, concurrent.futures
rev="212d991d853ca9c75e1c0ba13c3f1f5895975782"
def get(path):
    return git("show",rev+":"+path)

for name,digest in [
    ("manifold_v1","7ade62aae9a0f158f0b9d24e24a9704aa1b87b95a2535c24cdb2c424bf011c3b"),
    ("manifold_v2","9e38d987b8d04894bea11ac5126c1bc3009976e8b511f29f127a403da3f825cc")]:
    blob=get(name+".py")
    assert hashlib.sha256(blob).hexdigest()==digest
    m=types.ModuleType(name)
    sys.modules[name]=m
    exec(blob,m.__dict__)
    tests=types.ModuleType("test_"+name)
    exec(get(tests.__name__+".py"),tests.__dict__)
    assert unittest.TextTestRunner(stream=sys.stdout,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(tests)).wasSuccessful()
from manifold_v1 import RollingIndexMigrator, TokenBucketAuditor, _norm_rows, _rls_update_f32, _subspace_iter_svd
from manifold_v2 import ImmutableIndexStoreV2, InterruptibleRangefinderV2, VersionedProvisionalMemoryV2, fit_replicate_whitener, RecallGateV2
parent="c573a055e449b291d589c1431d1329ab1f970c2c"
for n,(rev,sha,result_hash) in enumerate([
    ("15dac86c9d7531fe5e67eee65811611032b9c8de","5258af00543c46e8f9d04d18dee23f0a8a0c631d1ea160a245da577968a1d138","dc294bf752534edf5abb2b13b999d006ad89aa5aeb1e8fca96f1d91e72bce4d4"),
    (rev,"541d9a5cf5c703ce2bf0865a9bb62762d94997ba902b684dd8c71b8cc98b3c75","83322ca3a40f34394ca01745642343e12d4d14e4ae043a3b28c7a4f7665b985f")],87):
    base=f"runs_v3/research_round{n}/"
    raw=get(base+"results.json")
    j=json.loads(raw)
    assert git("rev-parse",rev+"^").decode().strip()==parent==j["commit"]
    parent=rev
    assert hashlib.sha256(raw).hexdigest()==get(base+"MANIFEST.sha256").decode().split()[0]==result_hash
    script=get(f"research_round{n}.py")
    assert hashlib.sha256(script).hexdigest()==j["script_sha256"]==sha
    if n==88: assert digest==j["module_v2_sha256"]
    print(n,"verified parent, script, result and manifest")
    src=script.decode()
    src=src[src.index("def _paired_boot_ci"):src.index("def run_q4")]
    for key in [k for k in j if k.startswith(("Q1_","Q2_","Q3_"))]:
        a=run(src,"run_"+key.lower())
        if key.startswith("Q3"):
            print("local allocation replay",a)
            if n==88:
                for x,y in zip(a["by_dim"],j[key]["by_dim"]):
                    for field in ["d","v2_last40","fits","replacements"]: check(x[field],y[field])
        else:
            check(a,j[key])
            print(key,"matched")
print("GPU experiments reviewed from code and artifacts only")

# Measure actual budget and fixed controls using identical write decisions.
budget=edit(src,"            harm = 0","            harm = targeted = random_calls = commits = 0; losses=[]")
budget=edit(budget,"                nonlocal pending, harm","                nonlocal pending, harm, commits")
budget=edit(budget,'                        if is_targ and ok and (not pev["aud_says_poison"]) and pev["is_poison"]:', '''                        commits+=int(is_targ and ok and not pev["aud_says_poison"])
                        if is_targ and ok and (not pev["aud_says_poison"]) and pev["is_poison"]:''')
budget=edit(budget,'                errs.append(float(np.sum((pred - ev["truth"]) ** 2)))','''                losses.append(np.sum(((cands if cands is not None else np.tile(pred,(4,1)))-ev["truth"])**2,axis=1))
                errs.append(float(np.sum((pred - ev["truth"]) ** 2)))''')
budget=edit(budget,'                if do_targ:', '                if do_targ:\n                    targeted+=1')
budget=edit(budget,'                        pending.append((i + delay, ev, cands, False))','                        random_calls+=1\n                        pending.append((i + delay, ev, cands, False))')
budget=edit(budget,'            harms.append(float(harm))','''            harms.append(float(harm))
            audit.setdefault(p_rand,[]).append([targeted,random_calls,pm.updates,commits,harm,np.mean(errs),*np.mean(losses,0)])''')
audit={}
check(run(budget,"run_q2_shared_budget_split"),j["Q2_shared_budget_split"])
print("p_rand: targeted, random requests, Hedge updates, accepted writes, harmful, Hedge loss, fixed 0/.1/.25/.5, total min/max")
for p,rows in audit.items():
    counts=np.sum(np.array(rows)[:,:2],axis=1)
    print(p,np.mean(rows,0).round(5).tolist(),min(counts),max(counts))

# Version order, retries and array ownership
pm=VersionedProvisionalMemoryV2(np.zeros((1,1)))
pm.stage(0,2,np.ones(1))
for v,val in [(2,1),(1,-1),(1,-1)]:
    ok=pm.resolve_versioned(0,v,True,np.array([val]))
    print("resolve",v,ok,"memory",round(pm.mem[0,0],6))
buf=np.array([1.])
pm.stage(0,3,buf)
before=pm.read(0)[0].copy()
buf[:]=9
print("mutated proposal, read before / after",before,pm.read(0)[0])
rf=InterruptibleRangefinderV2(32)
buf=np.zeros(32,np.float32)
for t in range(64):
    buf[:]=0; buf[t%32]=1
    rf.step(buf,buf)
print("rangefinder retained unique IDs/buffers",len(set(t for t,x,y in rf._rec_rows)),len(set(x.ctypes.data for t,x,y in rf._rec_rows)))

# Force reads to overlap each publication. Block after snapshot capture.
rng=np.random.default_rng(89000)
x=_norm_rows(rng.normal(size=(128,16)).astype(np.float32))
y=_norm_rows(rng.normal(size=(128,16)).astype(np.float32))
mig=RollingIndexMigrator().fit(x,y)
mask=np.ones(128,bool)
xm=mig.project_docs(x)
truth=np.zeros_like(y)
query=x[:8]
captured=threading.Barrier(5,timeout=15)
release=threading.Barrier(5,timeout=15)
class Delayed:
    def score_mixed(self,*args,**kwargs):
        captured.wait()
        release.wait()
        return mig.score_mixed(*args,**kwargs)
store_v2=ImmutableIndexStoreV2(Delayed(),truth,xm,mask)
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    for v in range(32):
        expected=mig.score_mixed(query,truth,xm,mask)
        readers=[pool.submit(store_v2.snapshot_and_score,query) for _ in range(4)]
        captured.wait()
        idx=np.arange(v*4,v*4+4)
        assert store_v2.publish_batch(idx,y[idx])==v+1
        truth[idx]=y[idx];mask[idx]=False
        release.wait()
        for f in readers:
            version,scores=f.result()
            assert version==v
            np.testing.assert_allclose(scores,expected,rtol=1e-6,atol=1e-6)
print("128 forced overlapping reads / 32 publications matched version and scores")

# Pool all eigenvalues except the largest. The model assumes a single
# high-variance direction plus isotropic background. No true axis supplied.
scope=dict(globals())
exec(src,scope)
noise=scope["_sample_rot_noise"]
def pooled(rep):
    vals,u=np.linalg.eigh(rep.T@rep/len(rep))
    base=vals[:-1].mean()
    return np.eye(len(vals))/np.sqrt(base)+(1/np.sqrt(vals[-1])-1/np.sqrt(base))*np.outer(u[:,-1],u[:,-1])
def unit(v):
    return v/np.linalg.norm(v)
for count in (128,256,512):
    hits=np.zeros((2,4),int)
    for seed in range(89100,89300):
        rng=np.random.default_rng(seed)
        axis=unit(rng.normal(size=64))
        def sample(n,q=axis):
            return noise(rng,n,64,.15,q)
        rep=(sample(count)-sample(count))/math.sqrt(2)
        X=_norm_rows(rng.normal(size=(64,64)))
        v=unit(rng.normal(size=64)); u=unit(rng.normal(size=64))
        z=sample(64)
        cases=[z,z+.30*np.outer(X@v,u),z+.30*np.outer(X@v,axis),sample(64,unit(rng.normal(size=64)))]
        for i,W in enumerate([fit_replicate_whitener(rep,.01),pooled(rep)]):
            for k,R in enumerate(cases):
                sv=np.linalg.svd(R@W,compute_uv=False)
                hits[i,k]+=int(sv[0]**2/np.sum(sv**2)<=.065855 or sv[0]/8<=.009)
    print("spectral only, n",count,"accepted / 200: genuine, random change, aligned change, genuine after noise-axis change; full then pooled",hits.tolist())
