"""python round86_check.py PATH_TO_EXETASIS_CHECKOUT (NumPy required)."""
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
rev="c573a055e449b291d589c1431d1329ab1f970c2c"
def get(path):
    return git("show",rev+":"+path)
base="runs_v3/research_round86/"
raw=get(base+"results.json")
j=json.loads(raw)
assert git("rev-parse",rev+"^").decode().strip()==j["commit"]=="82ab7567879ff70b609bacfaac5bef4b4b3c3585"
assert hashlib.sha256(raw).hexdigest()==get(base+"MANIFEST.sha256").decode().split()[0]=="8da99b7a9fbdc4f80b7a0abf2a436a031fd503d3a0c23151c4b4b7720bdca689"
script=get("research_round86.py")
assert hashlib.sha256(script).hexdigest()==j["script_sha256"]=="b5e6736d9628e4d066f41be2b517e7dc8541ee8c48b60f1bcd27eb8b7566474b"
module=get("manifold_v1.py")
assert hashlib.sha256(module).hexdigest()=="7ade62aae9a0f158f0b9d24e24a9704aa1b87b95a2535c24cdb2c424bf011c3b"
print("Verified R86 parent, script, module, JSON and manifest")
m=types.ModuleType("manifold_v1")
sys.modules[m.__name__]=m
exec(module,m.__dict__)
from manifold_v1 import RollingIndexMigrator, TokenBucketAuditor, _norm_rows, _rls_update_f32, _subspace_iter_svd
src=script.decode()
src=src[src.index("def _paired_boot_ci"):src.index("def _multi_qrel_mrr_arr")]
def stable(x):
    return {k:stable(v) for k,v in x.items() if k not in ("p99_us_untraced","max_us_untraced","tracemalloc_parity_d128")} if isinstance(x,dict) else x

import tracemalloc
for key in ("Q1_external_dirs","Q2_actual_served_blend","Q3_interruptible_challenger"):
    a=run(src,"run_"+key.lower())
    check(stable(a),stable(j[key]))
    print(key,"matched excluding timing and allocator peaks")
print("Q4 artifact/code review only")

# Q1. Calibrate leading energy fraction on independent isotropic windows.
# Keep the existing magnitude requirement. Add a clean anisotropic-noise control.
variant=src
variant=edit(variant,"if lead_frac > 0.18 and","if lead_frac > cutoff and")
variant=edit(variant,"        Xs.append(X); Ys.append(Y)",'''        if color and si==4:
            # Total expected noise power stays ns^2. Concentrate 10% on one axis.
            signal=X @ (F0 + Dt).T
            Y=signal+np.sqrt(.90)*(Y-signal)
            Y[:,0]+=ns*math.sqrt(.10)*rng.normal(size=dwell)
            Y=Y.astype(np.float32)
        Xs.append(X); Ys.append(Y)''')
env=dict(globals())
exec(variant,env)
scenarios=["clean","n08","n15","ext_both_0.30_0.01","ext_both_0.30_0.08","ext_both_0.30_0.15","n15_colored"]
for k in [32,64,128]:
    rng=np.random.default_rng(87000+k)
    ratios=[]
    for _ in range(2000):
        r=rng.normal(size=(k,64))
        ratios.append(np.linalg.svd(r,compute_uv=False)[0]**2/np.sum(r*r))
    threshold=float(np.quantile(ratios,.99))
    for cutoff in ([.18,threshold] if k==32 else [threshold]):
        env["cutoff"]=cutoff
        print("K",k,"threshold",round(cutoff,6),"D0 restores / wrong switches per 100")
        for name in scenarios:
            env["color"]=name.endswith("_colored")
            rows=[env["_eval_q1"](seed,name.split("_colored")[0],"r86_sv1_energy",k) for seed in range(87100,87200)]
            print(name,np.sum(rows,axis=0).tolist())

# Q2 matched controls. Freeze Hedge at initial uniform mixture and compare
# a separate synthetic correction on the same accepted observations.
q2=edit(src,'policies = ("w=0.00",','policies = ("w=0.2125","w=0.00",')
q2=edit(q2,'    ci_10 =','    snapshots.append(res)\n    ci_10 =')
q2=edit(q2,'                                y_indep = pev["prop"]','''                                y_indep = pev["prop"]
                                if pol=="hedge_served_actual":
                                    counts.append(int(pev["is_poison"]))
                                if independent:
                                    y_indep=pev["truth"]+np.random.default_rng(seed*1000+vid_p).normal(size=d)*0.05''')
snapshots=[]
tools_env=dict(globals())
exec(src,tools_env)
for independent in [False,True]:
    counts=[]
    out=run(q2,"run_q2_actual_served_blend")
    print("Q2 independent simulated target",independent,"scores, biased proposals",len(counts),sum(counts))
    print({k:round(float(v),6) for k,v in out["served_mse"].items()})
    data=snapshots[-1]
    for ref in ["w=0.2125","w=0.25","w=0.50"]:
        print("Hedge minus",ref,np.round(tools_env["_paired_boot_ci"](np.array(data["hedge_served_actual"]),np.array(data[ref])),6).tolist())
# Q3 keep the same fit time, substituting the preceding 16 unique rows.
q3=edit(src,"list(rec_X[-16:]); c_Y = list(rec_Y[-16:])","list(rec_X[-17:-1]); c_Y = list(rec_Y[-17:-1])")
q3=edit(q3,"                        Xc = np.vstack(c_X[-32:]);","                        assert len({a.ctypes.data for a in c_X[-32:]})==32\n                        Xc = np.vstack(c_X[-32:]);")
fixed=run(q3,"run_q3_interruptible_challenger")
for regime,row in j["Q3_interruptible_challenger"].items():
    if "periodic_64" in row:
        print("Q3 periodic / interruptible / unique",regime,[round(v["full_lat_l2"],6) for v in [row["periodic_64"],row["interruptible"],fixed[regime]["interruptible"]]])

# K64 stress test with concentrated noise on one coordinate. Simulate
# an independent noise-only calibration sample, matched or axis-mismatched.
profile=edit(variant,"sv_r = np.linalg.svd(R_m, compute_uv=False)","sv_r = np.linalg.svd(R_m / scales, compute_uv=False)")
profile=edit(profile,"    F0, X_all, Y_all, dwell = _gen_q1_stream(seed, scen)",'''    global scales
    prng=np.random.default_rng(500000+seed)
    profile_noise=math.sqrt(.9/64)*prng.normal(size=(256,64))
    profile_noise[:,axis]+=math.sqrt(.1)*prng.normal(size=256)
    scales=np.sqrt(np.mean(profile_noise**2,axis=0)*64) if adjust else np.ones(64)
    F0, X_all, Y_all, dwell = _gen_q1_stream(seed, scen)''')
profile_env=dict(globals(),color=True,cutoff=.065855)
exec(profile,profile_env)
for adjust,axis in [(False,0),(True,0),(True,1)]:
    profile_env.update(adjust=adjust,axis=axis)
    for name in ["n15","ext_both_0.30_0.15"]:
        vals=[profile_env["_eval_q1"](seed,name,"r86_sv1_energy",64) for seed in range(87300,87400)]
        print("K64 colored noise, normalize / calibration axis / regime / restores / wrong",adjust,axis,name,np.sum(vals,axis=0).tolist())
