"""python round83_check.py PATH_TO_EXETASIS_CHECKOUT (NumPy required)."""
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
rev="717bab8567fe10d7604f9509f8ffd836a941b91f"
def get(path):
    return git("show",rev+":"+path)
base="runs_v3/research_round83/"
raw=get(base+"results.json")
j=json.loads(raw)
assert git("rev-parse",rev+"^").decode().strip()==j["commit"]=="373192ec188870f8e27d9fa1940a2c66b6570f3a"
assert hashlib.sha256(raw).hexdigest()==get(base+"MANIFEST.sha256").decode().split()[0]=="942208f7d107df3835b5c622562d1bbc6afb2914a77479bd7fc3cb6fcf600c07"
script=get("research_round83.py")
assert hashlib.sha256(script).hexdigest()==j["script_sha256"]=="d0c04d4221792d042651ea4c545905b128180c8201aff0e3dcd3bb922847bb0d"
module=get("manifold_v1.py")
assert hashlib.sha256(module).hexdigest()=="7ade62aae9a0f158f0b9d24e24a9704aa1b87b95a2535c24cdb2c424bf011c3b"
print("Verified R83 parent, script, module, JSON and manifest")
m=types.ModuleType("manifold_v1")
sys.modules[m.__name__]=m
exec(module,m.__dict__)
from manifold_v1 import RollingIndexMigrator, TokenBucketAuditor, _norm_rows, _rls_update_f32, _subspace_iter_svd
src=script.decode()
src=src[src.index("def _paired_boot_ci"):src.index("def _multi_qrel_mrr_arr")]
def stable(x):
    return {k:stable(v) for k,v in x.items() if k!="p95_us"} if isinstance(x,dict) else x

for key in ("Q1_provisional_utility","Q2_fair_challenger","Q3_calibrated_unbiased_S"):
    a=run(src,"run_"+key.replace("Q","q").replace("calibrated_unbiased","calibrated"))
    check(stable(a),stable(j[key]))
    print(key,"matched excluding timing")
print("Q4 artifact/code review only")
# Q1. Hold audit history and supersession fixed. Compare forecasts across
# read weights on the same events, including zero (version-aware control).
q1=src[:src.index("def _run_rf_q2")]
q1=edit(q1,"83100, 83100 + n_seeds","84100, 84100 + n_seeds")
q1=edit(q1,"seed + delay * 19","seed")
q1=edit(q1,"pred = 0.5 * mem[fid] + 0.5 * prov[fid][1]","pred = mem[fid]")
q1=edit(q1,"                    served_errs.append", """                    if pol == "provisional_blend":
                        v = prov[fid][1] if fid in prov else mem[fid]
                        p = mem[fid] + weights[:,None]*(v-mem[fid])
                        errors.setdefault(delay,[]).append(np.sum((p-ev['truth'])**2,axis=1))
                    served_errs.append""")
weights=np.array([0,.25,.5,.75,1])
print("Q1 frozen streams, weights",weights,"mean squared L2 and paired 95% bootstrap (0.5 minus 0)")
env=dict(globals())
exec(src,env)
for shift,bias in [(.08,.2),(0,.2),(.08,.35)]:
    errors={}
    variant=edit(edit(q1,"rng.random() < 0.08",f"rng.random() < {shift}"),"0.20 * rng.normal(size=d)",f"{bias} * rng.normal(size=d)")
    out=run(variant,"run_q1_provisional_utility")
    for dl,data in errors.items():
        a=np.array(data).reshape(20,160,5).mean(1)
        check(float(a[:,0].mean()),out[f"delay={dl}"]["summary"]["provisional_blend"]["served_mse"])
        print(shift,bias,dl,a.mean(0).round(5).tolist(),np.round(env["_paired_boot_ci"](a[:,2],a[:,0]),5).tolist())

# Q2. Inspect live named NumPy arrays at first candidate fit, excluding
# incoming stream, error logs, Python objects and library scratch.
live={}
q2=edit(src,"                        c_X = []; c_Y = []; inc_ev_err = []; chl_ev_err = []", """                        if not live:
                            for nm,arr in zip("X_buf Y_buf Z_buf Vt_y Xc Yc Zc Vt_c U0 M Uc Mc".split(),
                                    (X_buf,Y_buf,Z_buf,Vt_y,Xc,Yc,Zc,Vt_c,U0,M,Uc,Mc)):
                                live[nm]=arr.nbytes
                        c_X = []; c_Y = []; inc_ev_err = []; chl_ev_err = []""")
env["live"]=live
exec(q2,env)
rng=np.random.default_rng(84000)
x=_norm_rows(rng.normal(size=(128,128)).astype(np.float32))
env["_run_rf_q2"](x,x,x,16,"periodic_fair_challenger")
print("Q2 named bytes",live,sum(live.values()))

# Q3. Keep R83 geometry and gate fixed, changing one singular value.
print("Q3 decoy strength, population ideal mean S, wrong switches / 100")
for strength in [1.1,.8,.5,.3]:
    varied=edit(src," + 1.1 * np.outer(Un",f" + {strength} * np.outer(Un")
    exec(varied,env)
    count=sum(env["_eval_q3_S"](s,"decoy_shared_subspace",32,.15)[1] for s in range(84200,84300))
    print(strength,round(strength**2+.35**2,5),count)
# Exploratory directional check. Freeze threshold before scoring fresh streams.
def direction_ok(cu,cv,X,R):
    norms=np.linalg.norm(cu,axis=0)
    i=int(np.argmin(norms))
    if norms[i]<1e-6:
        return False
    z=np.asarray(X)@cv[:,i]
    e=np.asarray(R)@(cu[:,i]/norms[i])
    return abs(float(z@e)) < .5*float(norms[i]*(z@z))

directional=edit(src,"if S_stat < S_thr:","if S_stat < S_thr and direction_ok(cu,cv,pending_x,pending_rc):")
print("Q3 fresh paired streams 84400-84499, (D0 restores, wrong switches) baseline / plus directional test")
for sc,strength in [("clean_return",1.1),("noisy_return_0.08",1.1),("noisy_return_0.15",1.1),
                    ("decoy_shared_subspace",1.1),("decoy_shared_subspace",.5),("decoy_shared_subspace",.3)]:
    counts=[]
    for code in [src,directional]:
        scope=dict(globals())
        exec(edit(code," + 1.1 * np.outer(Un",f" + {strength} * np.outer(Un"),scope)
        trials=[scope["_eval_q3_S"](seed,sc,32,.15)[:2] for seed in range(84400,84500)]
        counts.append(np.sum(trials,axis=0).tolist())
    print(sc,strength,counts)
