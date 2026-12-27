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

from manifold_v1 import _norm_rows
from manifold_v2 import pooled_T
src=script.decode().split("def main(")[0]
# Rounding sensitivity of the exact-count baseline.
s=src.replace("if new_d < old_d:", "if new_d < old_d - 1e-12:").replace("elif new_d > old_d:", "elif new_d > old_d + 1e-12:")
print("absolute tie tolerance 1e-12")
execute(s)["run_q2_candidate_derived_gate"]()

def fit_noise(g,n,d=16):
    xf=_norm_rows(g.normal(size=(n,d)))
    yf=xf+.05*g.normal(size=xf.shape)/np.sqrt(d)
    u,_,vt=np.linalg.svd(yf.T@xf)
    return u@vt

def score(seed,n):
    g=np.random.default_rng(seed)
    fit=fit_noise(g,n)
    x=_norm_rows(g.normal(size=(64,16)))
    y=x+.05*g.normal(size=x.shape)/4
    out=[]
    for deg in (0,5,10,20):
        a=np.deg2rad(deg)
        rot=np.eye(16)
        rot[:2,:2]=[[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]
        out.append(pooled_T(y-x@(rot@fit).T,x))
    return out

for size in (32,64,256):
    cut=np.quantile([score(i,size)[0] for i in range(2100000,2100800)],.95)
    results=np.array([score(i,size) for i in range(2200000,2201000)])
    print("size threshold accept /1000 at 0 5 10 20 degrees",size,cut,(results<cut).sum(0))
    code=src.replace("            # Observed held-out", """            fit=np.random.default_rng([1800000,i,t])
            xf=_norm_rows(fit.normal(size=(size,d)))
            yf=xf@D_cand.T+.05*fit.normal(size=(size,d))/np.sqrt(d)
            u,_,vt=np.linalg.svd(yf.T@xf)
            D_cand=u@vt
            # Observed held-out""").replace("thr = float(np.quantile(cal, 0.95))","thr = cut").replace("        # Exact realized", """        counts.append((sum(gate_passes[t] for t in (10,11,12,25,26,27)),sum(gate_passes)))
        # Exact realized""")
    e=execute(code)
    e.update(cut=cut,size=size,counts=[])
    with contextlib.redirect_stdout(io.StringIO()):
        result=e["run_q2_candidate_derived_gate"]()
    good,total=np.sum(e["counts"],axis=0)
    print("recalibrated current /360, stale /2040",good,total-good,"gate",result["gate_enabled"])
