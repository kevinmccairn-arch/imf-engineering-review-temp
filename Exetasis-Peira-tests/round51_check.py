"""python round51_check.py PATH_TO_EXETASIS_CHECKOUT (NumPy required)."""
import contextlib, hashlib, io, json, math, subprocess, sys, time
from typing import Any, Dict, List
import numpy as np

rev = "3096e5f3af04e98279c1fcf251d0030ce577d9b5"
base = "runs_v3/research_round51/"
def git(*args):
    return subprocess.check_output(["git", "-C", sys.argv[1], *args])
def get(path):
    return git("show", rev + ":" + path)

raw = get(base + "results.json")
j = json.loads(raw)
assert git("rev-parse", rev+"^").decode().strip() == j["commit"] == "0a5c96fb5e19c82fba41d03e46533d004ffe39e6"
digest = hashlib.sha256(raw).hexdigest()
assert digest == get(base+"MANIFEST.sha256").decode().split()[0] == "d221012b8d7fd9c5335f42f4c3a8cd73819accb5f117723656e7e1cf35292873"
script = get("research_round51.py")
if hashlib.sha256(script).hexdigest() != j["script_sha256"] or j["script_sha256"] != "79964cc43e9446fc4845a0458e12d72dbf18355401accb4134faf9951d768491":
    raise ValueError("Unexpected source")
print("Verified parent, script and artifact", digest)
src = script.decode()
src = src[src.index("def run_r5_capacity"):src.index("def main(")]
def run(code, name):
    env = dict(globals())
    exec(code, env)
    with contextlib.redirect_stdout(io.StringIO()):
        return env[name]()
def check(a,b):
    if isinstance(b, dict):
        assert a.keys()==b.keys()
        for k in b:
            if k!="elapsed_s":
                check(a[k],b[k])
    elif isinstance(b,list):
        assert len(a)==len(b)
        for x,y in zip(a,b):
            check(x,y)
    elif isinstance(b,float):
        np.testing.assert_allclose(a,b,atol=1e-8,rtol=1e-6)
    else:
        assert a==b
for key,fn in zip(["R5_geometric_capacity","R6_collision_prediction","R7_autonomous_consolidation","R10_compositional_retrieval"],
                  ["run_r5_capacity","run_r6_collision_prediction","run_r7_consolidation","run_r10_composition"]):
    check(run(src,fn),j[key])
    print(key,"matched excluding runtime")
rows=j["R5_geometric_capacity"]["rows"]
for rho in [0,.5,.85,.95]:
    print("10% noise largest passing load by d",rho,[max([int(k) for k,v in r["mse_curve"].items() if v["norm_mse_noise10"]<=.05],default=0) for r in rows if r["rho"]==rho])
# Preserve original input streams by appending a single extra load after the original grid.
fine=run(src.replace("for N in Ns:", "for N in Ns + [d+1]:"),"run_r5_capacity")
print("d+1 passes",[(r["d"],r["rho"]) for r in fine["rows"] if r["mse_curve"][str(r["d"]+1)]["norm_mse_clean"]<=.05])
for k in ["contradictory","compatible"]:
    r=j["R6_collision_prediction"][k]
    print(k,r)
# Vary false sign consistency while consuming the same RNG draws.
for stable in (False,True):
    for alpha in (.005,.001):
        code=src.replace("0.995 * M_sel + 0.005",f"{1-alpha} * M_sel + {alpha}")
        code=code.replace("y = sgn * Vf_base", "y = " + ("1.0" if stable else "sgn") + " * Vf_base")
        code=code.replace("M_sel = np.zeros","counts = [0,0]; M_sel = np.zeros").replace("M_sel = 0.","counts[int(gid>=n_true)] += 1; M_sel = 0.")
        code=code.replace('out = {\n        "T_updates"', 'out = {"counts":counts,\n        "T_updates"')
        r=run(code,"run_r7_consolidation")
        print("stable distractors",stable,"alpha",alpha,"accepted true/false",r["counts"],r["selective_consistency"])
# Invertible anisotropic relations with determinant magnitude one.
for a in (1.,1.05,1.1):
    code=src.replace("T_true.append(Q)",f"T_true.append(Q * np.array([{a},1/{a}]*8))")
    print("axis scale",a,run(code,"run_r10_composition")["noisy_sigma_008"]["L=16"])

# Measure in-sample new task error alongside the original damage metric.
code=src.replace("n_pairs = 60","n_pairs = 60; extra = []").replace(
    "if mode == \"contradictory\":",
    """extra.append([np.mean((X @ w.T - Y_B)**2) for w in (W0,W_unr,W_pro,W_hyb)])
            if mode == "contradictory":""").replace("return out","return np.array(extra)")
extra=run(code,"run_r6_collision_prediction")
assert extra.shape==(120,4)
for i,mode in enumerate(["contradictory","compatible"]):
    print(mode,"B MSE before/unrestricted/protected/hybrid",extra[i::2].mean(0))
