"""python round82_check.py PATH_TO_EXETASIS_CHECKOUT (NumPy required)."""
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
rev="373192ec188870f8e27d9fa1940a2c66b6570f3a"
def get(path):
    return git("show",rev+":"+path)
base="runs_v3/research_round82/"
raw=get(base+"results.json")
j=json.loads(raw)
assert git("rev-parse",rev+"^").decode().strip()==j["commit"]=="c496fd296a2c491aa5e0c9146482d4141058fa57"
assert hashlib.sha256(raw).hexdigest()==get(base+"MANIFEST.sha256").decode().split()[0]=="a3cd408e868f021a52c9550078d5744471e37ba1e2bf30b9ba22c07f51839fd9"
script=get("research_round82.py")
assert hashlib.sha256(script).hexdigest()==j["script_sha256"]=="ca41e5767425236dd4c1c31363a719d51eccf2464cc1516fb25b9221de680ebd"
module=get("manifold_v1.py")
assert hashlib.sha256(module).hexdigest()=="7ade62aae9a0f158f0b9d24e24a9704aa1b87b95a2535c24cdb2c424bf011c3b"
print("Verified R82 parent, script, module, JSON and manifest")
m=types.ModuleType("manifold_v1")
sys.modules[m.__name__]=m
exec(module,m.__dict__)
from manifold_v1 import RollingIndexMigrator, TokenBucketAuditor, _norm_rows, _rls_update_f32, _subspace_iter_svd
src=script.decode()
src=src[src.index("def _paired_boot_ci"):src.index("def _multi_qrel_mrr_arr")]
for key in ("Q1_permanent_writes","Q2_noise_vs_shift","Q3_unbiased_cross_moment"):
    check(run(src,"run_"+key.lower()),j[key])
    print(key,"matched")
print("Q4 artifact/code review only")
# Inspect actual permanent states at the end of every event and after flushing.
audit=edit(src,"                for i, ev in enumerate(events):","""                trajectory = []
                for i, ev in enumerate(events):
                    trajectory.append(mem.copy())""")
audit=edit(audit,"                final_truth =","""                trajectory.append(mem.copy())
                if pol == 'audit_only':
                    reference = np.stack(trajectory)
                if pol == 'reversible_provisional':
                    assert np.array_equal(reference, np.stack(trajectory))
                    matches.append(seed)
                final_truth =""")
matches=[]
run(audit,"run_q1_permanent_writes")
print("Q1 identical audit-only / provisional permanent trajectories",len(matches),"/ 100")
assert len(matches)==100

# Controlled exploratory Q2 comparison. Same generator, fresh seeds.
# Periodic candidate every 64 samples. Train on 32, score 32 before updates.
def periodic(X,Y_obs,Y_lat,r,mode):
    if mode!="challenger_basis":
        return original(X,Y_obs,Y_lat,r,mode)
    def fit(start):
        xx=X[start:start+2*r]
        yy=Y_obs[start:start+2*r]
        u=np.linalg.svd(yy,full_matrices=False)[2][:r].T.copy()
        mat=np.zeros((r,X.shape[1]),np.float32)
        z=yy@u
        for _ in range(20):
            for x,v in zip(xx,z):
                mat+=0.9*np.outer(v-mat@x,x)
        return u,mat
    def score_update(pair,x,y):
        u,mat=pair
        z=mat@x
        pred=u@z
        mat+=np.outer(u.T@y-z,x)/(float(x@x)+1e-6)
        return pred
    losses=[]; swaps=0
    for t,(x,y,truth) in enumerate(zip(X,Y_obs,Y_lat)):
        if t<2*r:
            losses.append(np.linalg.norm(truth))
            continue
        if t==2*r:
            active=fit(0)
        if t>=96 and t%64==32:
            candidate=fit(t-32)
            a=b=0.
        pred=score_update(active,x,y)
        losses.append(np.linalg.norm(pred-truth))
        if t>=96 and t%64>=32:
            alt=score_update(candidate,x,y)
            a+=np.linalg.norm(pred-y)
            b+=np.linalg.norm(alt-y)
            if t%64==63 and b<0.95*a:
                active=candidate
                swaps+=1
    return dict(last40_lat_l2=np.mean(losses[-40:]),full_lat_l2=np.mean(losses),refreshes=swaps)

env=dict(globals())
exec(src,env)
original=env["_run_rf_mode"]
env["_run_rf_mode"]=periodic
exec(edit(src[src.index("def run_q2_noise_vs_shift"):src.index("def _gen_q3_stream")],
          "range(82200, 82200 + n_seeds)","range(83000, 83000 + n_seeds)"),env)
with contextlib.redirect_stdout(io.StringIO()):
    rows=env["run_q2_noise_vs_shift"]()
print("Q2 fresh seeds. Last40 latent, full latent, replacements. Columns off / R81 / periodic")
for scenario in ("stationary","abrupt_shift","gradual_shift"):
    for noise,record in rows[scenario].items():
        print(scenario,noise,*["/".join("%.4f"%rec[k] for k in ("last40_lat_l2","full_lat_l2","refreshes")) for rec in record.values()])
# Jitter shift timing independently of the 64-step cadence.
print("Q2 random onset [160,320], sigma=.15, last40 / full / swaps, 40 fresh streams")
for gradual in [False,True]:
    results=[]
    for seed in range(84000,84040):
        rng=np.random.default_rng(seed)
        start=int(rng.integers(160,321))
        def basis():
            return np.linalg.qr(rng.normal(size=(128,8)))[0].astype(np.float32)
        x=_norm_rows(rng.normal(size=(512,128)).astype(np.float32))
        y1,y2=[x@(basis()@basis().T) for _ in range(2)]
        w=np.clip((np.arange(512)-start+1)/(128 if gradual else 1),0,1).astype(np.float32)[:,None]
        y=(1-w)*y1+w*y2
        obs=y+0.15*rng.normal(size=y.shape).astype(np.float32)/math.sqrt(128)
        recs=[periodic(x,obs,y,16,mode) for mode in ["no_refresh","r81_orth_ratio","challenger_basis"]]
        results.append([[rec[k] for k in ("last40_lat_l2","full_lat_l2","refreshes")] for rec in recs])
    arr=np.array(results)
    print("gradual" if gradual else "abrupt",arr.mean(0).round(5).tolist())
    print("Full stream periodic wins vs R81",int((arr[:,2,1]<arr[:,1,1]).sum()))

# Ideal D0 cache, unselected windows. Rotate missing singular vectors onto axis 0.
print("Q3 population mean",(1.1**2+.35**2)/64**2)
for k in [8,32,128]:
    vals=[]
    for seed in range(85000,87000):
        rng=np.random.default_rng(seed)
        x=_norm_rows(rng.normal(size=(k,64)))
        u,v=_norm_rows(rng.normal(size=(2,64)))
        residual=1.1*np.outer(x@v,u)
        residual[:,0]-=.35*x[:,0]
        residual+=.01*rng.normal(size=x.shape)/8
        vals.append(env["_unbiased_T"](residual,x))
    print("K, mean T, fraction below .0005",k,round(np.mean(vals),8),np.mean(np.array(vals)<.0005))
