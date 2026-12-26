"""python round90_check.py PATH_TO_EXETASIS_CHECKOUT (NumPy required)."""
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
rev="c3922236c6a3c2849ec3d7ca7db06fbbfb8163d9"
def get(path):
    return git("show",rev+":"+path)

for name,digest in [
    ("manifold_v1","7ade62aae9a0f158f0b9d24e24a9704aa1b87b95a2535c24cdb2c424bf011c3b"),
    ("manifold_v2","d59b536364ce48a17176cc6a69bc1a2c8772196bfaf46797dcbc4ad39b801c9e")]:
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
base="runs_v3/research_round90/"
raw=get(base+"results.json")
j=json.loads(raw)
assert git("rev-parse",rev+"^").decode().strip()==j["commit"]=="41143f63ec477c93bc91c2e62846e2f9bcc020e9"
assert hashlib.sha256(raw).hexdigest()==get(base+"MANIFEST.sha256").decode().split()[0]=="5ae91939722b5dd3eb96d1c351313a6a4ef8f5450bf4b923fab6c85084b433b7"
script=get("research_round90.py")
assert hashlib.sha256(script).hexdigest()==j["script_sha256"]=="f1f5176dc08ea3d0b6eac55f6d9b3ce4c67eb7bd45c53c82d0c35b7121ec5bac"
assert digest==j["module_v2_sha256"]
print("Verified R90 parent, modules, script, result and manifest")
src=script.decode()
src=src[src.index("def run_q1"):src.index("def main(")]
for k in j:
    if k.startswith("Q"):
        check(run(src,"run_"+k.lower()),j[k])
        print(k,"matched")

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

# Confirm JSON round-trip with pending stage and learned weights.
pm=VersionedProvisionalMemoryV2(np.zeros((2,2)))
pm.stage(0,1,np.ones(2))
_,saved=pm.read(0)
pm.resolve_versioned(0,1,True,np.ones(2),saved,np.ones(2),commit_write=False)
pm.stage(1,3,np.ones(2))
pm.resolve_versioned(1,4,True,-np.ones(2))
clone=pm.load_state(json.loads(json.dumps(pm.save_state())))
assert clone.save_state()==pm.save_state()
assert not clone.resolve_versioned(0,1,True,np.ones(2),saved,np.ones(2),commit_write=False)
assert not clone.resolve_versioned(1,3,True,np.ones(2))
print("roundtrip with learned weights, pending stage and duplicate feedback passed")

# Instrument write quality at actual resolution using truth as of the
# beginning of each tick. Advance simulator truth before scoring each read.
diag=edit(src,"            def _resolve(rt_max: int)","""            live=true_vals.astype(float).copy()
            changes=[]
            def _resolve(rt_max: int)""")
diag=edit(diag,"                        pre_loss =","""                        before=pm.mem[fid_p].copy()
                        pre_loss =""")
diag=edit(diag,"                            if post_loss < pre_loss:",'''                            current=live[fid_p]
                            diff=np.sum((pm.mem[fid_p]-current)**2)-np.sum((before-current)**2)
                            changes.append((diff,not np.array_equal(current,pev["truth"]), (diff<0)!=(post_loss<pre_loss)))
                            if post_loss < pre_loss:''')
diag=edit(diag,'                pred, cands = pm.read(fid)','                live[fid]=ev["truth"]\n                pred, cands = pm.read(fid)')
diag=edit(diag,"            useful_l.append(useful);",'''            stats.setdefault(p_rand,[]).append((np.mean(errs),perm_mse-base_mse,checks,changes))
            useful_l.append(useful);''')
stats={}
check(run(diag,"run_q2_permanent_quality"),j["Q2_permanent_quality"])
def interval(x):
    gen=np.random.default_rng(91100)
    return np.round(np.quantile(gen.choice(x,(10000,len(x))).mean(1),[.025,.975]),6).tolist()
control=np.array([a[0] for a in stats[.25]])
for prob,rows in stats.items():
    served,perm,checks,changes=zip(*rows)
    all_changes=[item for stream in changes for item in stream]
    print("p, mean checks, served minus .25 CI, perm CI",prob,np.mean(checks),interval(served-control),interval(perm))
    if all_changes:
        delta,shift,flip=np.array(all_changes).T
        print("writes, truth changed, classifications flipped, improved, worsened, mean benefit, mean cost",len(delta),int(shift.sum()),int(flip.sum()),sum(delta<0),sum(delta>0),round(-delta[delta<0].mean(),5),round(delta[delta>0].mean(),5))


pm=VersionedProvisionalMemoryV2(np.zeros((1,2)))
pm.stage(0,1,np.ones(2))
pm.resolve_versioned(0,2,False,-np.ones(2))
pm=pm.load_state(json.loads(json.dumps(pm.save_state())))
print("after v2 rejection and reload, read",pm.read(0)[0],"v1 accepted",pm.resolve_versioned(0,1,True,np.ones(2)))

scope=dict(globals())
exec(src,scope)
noise,avg=scope["_sample_rot_noise"],scope["_sample_avg_repeats"]
def probe(seed,K,rho):
    rng=np.random.default_rng(seed)
    d,sigma,m=64,.15,512//K
    q=rng.normal(size=d)
    q/=np.linalg.norm(q)
    rep=(noise(rng,256,d,sigma,q)-noise(rng,256,d,sigma,q))/math.sqrt(2)
    W=fit_pooled_whitener(rep)
    u=np.linalg.eigh(rep.T@rep)[1][:,-1]
    gen=avg(rng,K,d,sigma,q,m,rho)
    X=_norm_rows(rng.normal(size=(K,d)).astype(np.float32))
    v=rng.normal(size=d).astype(np.float32)
    v/=np.linalg.norm(v)
    alt=.30*np.outer(X@v,q.astype(np.float32))+avg(rng,K,d,sigma,q,m,rho)
    def score(R):
        Z=R@W
        G=Z.T@Z
        lead=np.linalg.eigvalsh(G)[-1]
        e=R@u
        return [lead/G.trace() if math.sqrt(lead/K)>.009 else 0,np.linalg.norm(X.T@e)**2/(e@e)-1]
    return [score(gen),score(alt)]
print("K m rho thresholds, accepted [genuine,wrong] of 400 each for spectral, axis, joint")
for K in (64,128,256,512):
    thresholds=np.quantile([probe(i,K,0)[0] for i in range(910000,910600)],.975,axis=0)
    for rho in ([0,.25] if K<512 else [0]):
        ok=np.array([probe(i,K,rho) for i in range(920000,920400)])<=thresholds
        print(K,512//K,rho,thresholds.round(6),ok[:,:,0].sum(0),ok[:,:,1].sum(0),ok.all(2).sum(0))
