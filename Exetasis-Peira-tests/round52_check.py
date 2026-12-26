"""python round52_check.py PATH_TO_EXETASIS_CHECKOUT (NumPy required)."""
import contextlib, hashlib, io, json, math, subprocess, sys, time
from typing import Any, Dict, List
import numpy as np

rev = "6d9e2cba6a675441fa5d8bed67f03e63a911e37a"
base = "runs_v3/research_round52/"
def git(*args):
    return subprocess.check_output(["git", "-C", sys.argv[1], *args])
def get(path):
    return git("show", rev + ":" + path)

raw = get(base + "results.json")
j = json.loads(raw)
assert git("rev-parse", rev+"^").decode().strip() == j["commit"] == "3096e5f3af04e98279c1fcf251d0030ce577d9b5"
digest = hashlib.sha256(raw).hexdigest()
assert digest == get(base+"MANIFEST.sha256").decode().split()[0] == "7ffb98b1583fac34e0dc7c509e12bfde586eaab699fb4b043cb485209d1ca8ba"
script = get("research_round52.py")
if hashlib.sha256(script).hexdigest() != j["script_sha256"] or j["script_sha256"] != "39efda00214d144fa094932bbbad7a87564afebbc0d78452d089485f0b5ad93a":
    raise ValueError("Unexpected source")
print("Verified parent, script and artifact", digest)
src = script.decode()
src = src[src.index("def run_q1_evidence_consolidation"):src.index("def main(")]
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
fns=["run_q1_evidence_consolidation","run_q2_stability_plasticity","run_q3_noisy_capacity","run_q4_adaptive_composition"]
keys=["Q1_evidence_consolidation","Q2_stability_plasticity_pareto","Q3_noisy_capacity_boundaries","Q4_adaptive_compositional_geometry"]
for key,fn in zip(keys,fns):
    check(run(src,fn),j[key])
    print(key,"matched excluding runtime")

# Preserve the exact stream and vary only false acceptance of stable misinformation.
code=src.replace("M_evid = np.zeros((d, d))","M_evid = np.zeros((5,d,d)); gate=np.random.default_rng(5277); counts=np.zeros(5)")
code=code.replace("""if ev_ok:
                    M_evid = (1.0 - alpha) * M_evid + alpha * outer""","""accept = np.full(5,ev_ok) | (gate.random() < np.array([0,.01,.05,.10,1.]))
                counts += accept
                M_evid[accept] = (1.0-alpha)*M_evid[accept]+alpha*outer""")
code=code.replace('out = {"alpha_matched"', 'return counts, [_ev(m) for m in M_evid]\n    out = {"alpha_matched"')
counts,results=run(code,fns[0])
check(results[0],j[keys[0]]["evidence_gated"])
check(results[-1],j[keys[0]]["consistency_only"])
for p,n,r in zip([0,.01,.05,.10,1.],counts,results):
    print("false acceptance",p,"writes",int(n),"rare cosine",r["rare_true_cos"],"false alignment",r["misinfo_absorb_cos"])

# Mean MSE is quadratic along the unrestricted update. Match mean B retrospectively.
code=src.replace("Wb = W0 + (np.eye(dv) - b * P_A) @ dW","Wb = W0 + b*dW")
steps={}
for mode,data in run(code,fns[1]).items():
    x=np.linspace(0,1,5)
    a,b=[np.polyfit(x,[r[k] for r in data["pareto"].values()],2) for k in ("mse_a","mse_b")]
    for beta,r in j[keys[1]][mode]["pareto"].items():
        step=min(np.roots(b-[0,0,r["mse_b"]]))
        steps[mode,float(beta.split('=')[1])]=float(step)
        assert 0<=step<=1.00001
        print(mode,beta,"B",r["mse_b"],"step",step,"A projected vs scalar",r["mse_a"],np.polyval(a,step))

# Repeat coarse capacity grid with independent seeds.
reps=[run(src.replace("52003",str(53000+i)),fns[2]) for i in range(30)]
for d in [64,128]:
    print("d",d,"correlation 30 seeds min median max",np.percentile([r["within_d_corr"][f"d={d}_sigma=0.15"] for r in reps],[0,50,100]))
# Mix relation types within a supplied path. Evaluate relative to mean target norm.
code=src.replace('families = ("orthogonal", "scaled_0.85", "anisotropic")','families = ("mixed",)').replace('if fam == "orthogonal":','if len(T_true)%3 == 0:').replace('elif fam == "scaled_0.85":','elif len(T_true)%3 == 1:').replace('res[f"L={L}"] = {','res[f"L={L}"] = {"norm":float(np.linalg.norm(xg,axis=1).mean()),')
rows=[run(code.replace("52004",str(54000+i)),fns[3])["mixed"]["errors"]["L=16"] for i in range(30)]
for k in ["orth","sorth","lin","adapt"]:
    print("mixed 16-hop mean relative L2",k,np.mean([r[k]/r["norm"] for r in rows]))
print("adaptive wins vs linear",sum(r["adapt"]<r["lin"] for r in rows),"/30")

# Freeze the calibrated multipliers and evaluate both policies on new pairs and fresh keys.
code=src.replace("52002","55002").replace("for b in betas:\n                Wb", """X = rng.normal(size=(128, dk))
            X /= np.linalg.norm(X,axis=1,keepdims=True)
            Y_A = X @ (P_A @ W_true).T
            Y_B = X @ (P_B @ (sgn * W_true)).T
            for b in betas:
                Wb""")
assert "size=(128, dk)" in code
proj=run(code,fns[1])
scalar=run(code.replace("Wb = W0 + (np.eye(dv) - b * P_A) @ dW","Wb = W0 + steps[mode,b]*dW"),fns[1])
for mode in proj:
    for beta,r in proj[mode]["pareto"].items():
        print("fresh",mode,beta,"projected",r,"scalar",scalar[mode]["pareto"][beta])
