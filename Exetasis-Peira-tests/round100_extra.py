"""Run with NumPy and a Git checkout of Exetasis-Peira as the first argument."""
import contextlib, hashlib, io, json, os, subprocess, sys, tempfile, types, unittest
from pathlib import Path
import numpy as np

def compare(a,b):
    if isinstance(b,dict):
        assert a.keys()==b.keys()
        for k in b:
            compare(a[k],b[k])
    elif isinstance(b,list):
        assert len(a)==len(b)
        for x,y in zip(a,b):
            compare(x,y)
    elif isinstance(b,float):
        np.testing.assert_allclose(a,b,rtol=1e-5,atol=1e-6)
    else:
        assert a==b,(a,b)

def git(*args):
    return subprocess.check_output(["git","-C",sys.argv[1],*args])

def get(path):
    return git("show",rev+":"+path)

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def execute(s):
    sys.modules["review"]=types.ModuleType("review")
    env=vars(sys.modules["review"])
    env["__file__"]=__file__
    exec(s,env)
    return env

parent="53417547873653e5e2ef50bb3594f4ceefc73af7"
rev="376e70bfce05bbe024406151124ee8704e052893"
expected="eeae882405426853cd2bfdf9661eec9449da2fc42b6980744b1d4787348b89bb"
n=100
base=f"runs_v3/research_round{n}/"
raw=get(base+"results.json")
j=json.loads(raw)
script=get(f"research_round{n}.py")
assert git("rev-parse",rev+"^").decode().strip()==j["commit"]==parent
parent=rev
assert digest(raw)==expected==get(base+"MANIFEST.sha256").decode().split()[0]
assert digest(script)==j["script_sha256"]
print(n,"verified parent, manifest, script and result")
for name in ["manifold_v1","manifold_v2"]:
    mod=types.ModuleType(name)
    sys.modules[name]=mod
    exec(get(name+".py"),mod.__dict__)

from manifold_v2 import grouped_T
src=script.decode().split("def main(")[0]
env=execute(src)
cut=j["Q1_grouped_T_transfer"]["thr_grouped_rho0"]
# Split some true pairs by giving the second row a fresh singleton ID.
for rho in (0,.5):
    count=np.zeros(4,dtype=int)
    for seed in range(1700000,1701000):
        X,N,ids,*_=env["_gen_512_grouped"](np.random.default_rng(seed),64,128,rho)
        for h,k in enumerate((0,6,13,32)):
            edited=ids.copy()
            edited[128:128+k]=np.arange(512,512+k)
            count[h]+=int(grouped_T(N,X,edited)<cut)
    print("rho",rho,"accepted genuine /1000 with 0,6,13,32 split pairs",count)

# Fit orthogonal candidates to disjoint noisy observations of the same
# scheduled source as the R100 proposal. Keep the verification data fixed.
# Test the original score against a directionally related independent query.
for size in (0,32,64,256):
    code=src.replace("            # Observed held-out", """            if size:
                fit=np.random.default_rng([1800000,i,t])
                xf=_norm_rows(fit.normal(size=(size,d)))
                yf=xf@D_cand.T+.05*fit.normal(size=(size,d))/np.sqrt(d)
                u,_,vt=np.linalg.svd(yf.T@xf)
                D_cand=u@vt
            # Observed held-out""")
    code=code.replace("        # Exact realized", """        gate_counts.append((sum(gate_passes[t] for t in (10,11,12,25,26,27)),sum(gate_passes)))
        # Exact realized""")
    code=code.replace("truth0, g_ok, _)","truth0, g_ok, q)").replace("scores = pm.mem @ truth0","scores = pm.mem @ (truth0+0.5*q)")
    probe=execute(code)
    probe.update(size=size,gate_counts=[])
    with contextlib.redirect_stdout(io.StringIO()):
        result=probe["run_q2_candidate_derived_gate"]()
    good,total=np.sum(probe["gate_counts"],axis=0)
    print("fit rows (0=exact)",size,"current accepted /360",good,"stale accepted /2040",total-good)
    for key in ("gate_enabled","random_exact_count","feedback_only"):
        rec=result[key]
        print(key,"served, rank, harmful",round(rec["mean_served_mse"],4),round(rec["mean_target_rank"],3),rec["total_harmful"])
# Balance reliability within each frequency group at fixed traffic.
variant=src.replace("truth = np.zeros(8, dtype=np.float64) if is_rare else p_vec","truth = np.zeros(8, dtype=np.float64) if fid % 2 else p_vec")
assert variant!=src
with contextlib.redirect_stdout(io.StringIO()):
    out=execute(variant)["run_q4_delayed_infrequent_facts"]()
for key,res in out["delay=100"].items():
    print("balanced reliability, delay 100",key,"hot rare",np.round(list(res.values()),4))
