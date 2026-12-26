"""python round89_check.py PATH_TO_EXETASIS_CHECKOUT (NumPy required)."""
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
rev="41143f63ec477c93bc91c2e62846e2f9bcc020e9"
def get(path):
    return git("show",rev+":"+path)

for name,digest in [
    ("manifold_v1","7ade62aae9a0f158f0b9d24e24a9704aa1b87b95a2535c24cdb2c424bf011c3b"),
    ("manifold_v2","8bfff019228c57a1a38cb89b549f2325d15df3139d4bc76a03655660c5c9ad25")]:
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
from manifold_v2 import fit_pooled_whitener
base="runs_v3/research_round89/"
raw=get(base+"results.json")
j=json.loads(raw)
assert git("rev-parse",rev+"^").decode().strip()==j["commit"]=="212d991d853ca9c75e1c0ba13c3f1f5895975782"
assert hashlib.sha256(raw).hexdigest()==get(base+"MANIFEST.sha256").decode().split()[0]=="272b71970964f8db98e2d482d88d749023268ddd201b144f2f1befe2d235dd61"
script=get("research_round89.py")
assert hashlib.sha256(script).hexdigest()==j["script_sha256"]=="8225f7bed4b5ff48f5ef1e540c5b6c970a1cd1d0edfa182ff7adb1abc0831230"
assert digest==j["module_v2_sha256"]
print("Verified R89 parent, modules, script, result and manifest")
src=script.decode()
src=src[src.index("def _paired_boot_ci"):src.index("def main(")]
for k in j:
    if k.startswith("Q"):
        check(run(src,"run_"+k.lower()),j[k])
        print(k,"matched")

# Older staged proposal remains readable after a newer direct resolution.
pm=VersionedProvisionalMemoryV2(np.zeros((1,1)))
pm.stage(0,1,np.array([1.]))
pm.resolve_versioned(0,2,True,np.array([-1.]))
print("committed version, staged version, permanent, served",pm.max_committed_vid[0],pm.prov[0][0],pm.mem[0,0],pm.read(0)[0][0])
# Failed validation must not consume a commit ID.
pm=VersionedProvisionalMemoryV2(np.zeros((1,2)))
try:
    pm.resolve_versioned(0,1,True,np.ones(3))
except ValueError:
    print("retry after invalid shape accepted",pm.resolve_versioned(0,1,True,np.ones(2)))

# Block on the first multiply after capture, before any score calculation.
rng=np.random.default_rng(90000)
X=_norm_rows(rng.normal(size=(200,16)).astype(np.float32))
Y=_norm_rows(rng.normal(size=(200,16)).astype(np.float32))
mig=RollingIndexMigrator().fit(X,Y)
xm=mig.project_docs(X)
mask=np.ones(len(Y),bool)
store=ImmutableIndexStoreV2(mig,Y,xm,mask)
cap=threading.Barrier(5,timeout=10)
go=threading.Barrier(5,timeout=10)
class Query(np.ndarray):
    def __matmul__(self,other):
        if not getattr(self,"paused",False):
            self.paused=True
            cap.wait()
            go.wait()
        return np.asarray(self) @ other
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    for version in range(32):
        target=mig.score_mixed(X[:8],Y,xm,mask)
        futures=[pool.submit(store.snapshot_and_score,X[:8].view(Query)) for _ in range(4)]
        cap.wait()
        ids=np.arange(4*version,4*version+4)
        Y[ids]*=-1
        mask[ids]=False
        assert store.publish_batch(ids,Y[ids])==version+1
        go.wait()
        for f in futures:
            v,scores=f.result()
            assert v==version
            np.testing.assert_allclose(scores,target,atol=1e-6,rtol=1e-6)
print("128/128 reads matched, publication after capture but before first multiply")

# Evaluate superseded reads and the cost of changing the retention policy.
instrument=edit(src,"            def _resolve(rt_max: int)","""            stale=[]
            def _resolve(rt_max: int)""")
instrument=edit(instrument,"                        if is_targ and ok and (not",'''                        if cleanup and is_targ and ok and not pev["aud_says_poison"]:
                            pm.prov.pop(pev["fid"],None)
                        if is_targ and ok and (not''')
instrument=edit(instrument,"                pred, cands = pm.read(fid)",'''                if fid in pm.prov and pm.prov[fid][0]<pm.max_committed_vid.get(fid,-1):
                    stale.append(fid)
                pred, cands = pm.read(fid)''')
instrument=edit(instrument,"            checks_l.append(checks_used);",'''            final=np.where(has_shift[:,None],shifted_vals,true_vals)
            perm_delta=np.mean(np.sum((pm.mem-final)**2,axis=1)-np.sum((true_vals-final)**2,axis=1))
            stats.setdefault(p_rand,[]).append([len(stale),np.mean(errs),np.mean(f50_e),perm_delta,clean_w,harm_w])
            checks_l.append(checks_used);''')
env=dict(globals())
exec(src,env)
for cleanup in (False,True):
    stats={}
    res=run(instrument,"run_q2_enforced_shared_budget")
    if not cleanup: check(res,j["Q2_enforced_shared_budget"])
    print("clear older stage after accepted write",cleanup)
    print("p_rand, reads behind resolution / 14400, mean served, paired served minus fixed .50 CI, final permanent minus unchanged CI")
    for p,rows in stats.items():
        stale,served,fixed,delta,clean,harm=np.array(rows).T
        ci=env["_paired_boot_ci"]
        print(p,int(stale.sum()),round(served.mean(),6),np.round(ci(served,fixed),6).tolist(),np.round(ci(delta,np.zeros_like(delta)),6).tolist())

# Compare averaging repeated outputs for the same input. The same shared
# noise component survives averaging when repeat correlation is positive.
scope=dict(globals())
exec(src,scope)
noise=scope["_sample_rot_noise"]
def unit(x):
    return x/np.linalg.norm(x)
trials=400
acc={}
for seed in range(90100,90100+trials):
    rng=np.random.default_rng(seed)
    q=unit(rng.normal(size=64))
    p=rng.normal(size=64)
    p=unit(p-q*(p@q))
    def draw(n):
        return noise(rng,n,64,.15,q)
    W=fit_pooled_whitener((draw(256)-draw(256))/math.sqrt(2))
    X=_norm_rows(rng.normal(size=(64,64)).astype(np.float32))
    z=X@unit(rng.normal(size=64))
    shared=draw(64)
    total=0
    for count in range(1,9):
        total=total+draw(64)
        if count not in [1,2,4,8]: continue
        for rho in [0,.25]:
            obs=math.sqrt(rho)*shared+math.sqrt(1-rho)*total/count
            for angle in [-1,0,30,90]:
                theta=math.radians(angle)
                R=obs if angle==-1 else obs+.30*np.outer(z,math.cos(theta)*q+math.sin(theta)*p)
                sv=np.linalg.svd(R@W,compute_uv=False)
                passed=(sv[0]**2/(sv@sv)<=.065855 or sv[0]/8<=.009)
                acc.setdefault((rho,count,angle),[]).append(int(passed))
print("spectral only, 400 paired windows; rho, repeats, genuine accepts, wrong at 0/30/90 degrees")
for rho in [0,.25]:
    for count in [1,2,4,8]:
        print(rho,count,[sum(acc[rho,count,ang]) for ang in [-1,0,30,90]])
