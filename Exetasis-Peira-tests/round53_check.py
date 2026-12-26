"""python round53_check.py PATH_TO_EXETASIS_CHECKOUT (NumPy required)."""
import heapq, contextlib, hashlib, io, json, math, subprocess, sys, time
from typing import Any, Dict, List, Tuple
import numpy as np

rev = "feee14c99d0a17b5271051e18d4dcfb43ab51910"
base = "runs_v3/research_round53/"
def git(*args):
    return subprocess.check_output(["git", "-C", sys.argv[1], *args])
def get(path):
    return git("show", rev + ":" + path)

raw = get(base + "results.json")
j = json.loads(raw)
assert git("rev-parse", rev+"^").decode().strip() == j["commit"] == "6d9e2cba6a675441fa5d8bed67f03e63a911e37a"
digest = hashlib.sha256(raw).hexdigest()
assert digest == get(base+"MANIFEST.sha256").decode().split()[0] == "e66de4bbab34978fa78b7194151293c5269fb3ec4fb7028657f4878280701ef3"
script = get("research_round53.py")
if hashlib.sha256(script).hexdigest() != j["script_sha256"] or j["script_sha256"] != "7e6636d28c6ed6ec4a4fdff46c4c9807cbcbb0d01daa3806165c314b1d63c785":
    raise ValueError("Unexpected source")
print("Verified parent, script and artifact", digest)
src = script.decode()
src = src[src.index("def run_q1_imperfect_corroboration"):src.index("def main(")]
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
fns=["run_q1_imperfect_corroboration","run_q2_geo_vs_scalar","run_q3_unfamiliar_cov_capacity","run_q4_autonomous_path_selection"]
keys=["Q1_imperfect_corroboration","Q2_geo_vs_scalar_protection","Q3_unfamiliar_cov_capacity","Q4_autonomous_path_selection"]
for key,fn in zip(keys,fns):
    check(run(src,fn),j[key])
    print(key,"matched excluding runtime")

# Add direction of the response to the original magnitude measure.
code=src.replace('return {"rare_true_cos": tc', 'return {"alignment":float(np.mean([np.dot(M@k,-v)/max(np.linalg.norm(M@k),1e-12) for k,v in zip(Km,Vm_true)])), "rare_true_cos": tc')
for r,old in zip(run(code,fns[0])["rows"],j[keys[0]]["rows"]):
    for m in ("single_noisy","majority_2of3"):
        align=r[m].pop("alignment")
        print(r["p_acc"],m,"false alignment",align)
    r["consistency_only"].pop("alignment")
    check(r,old)

# Solve for equal old-task error. Validate each fitted quadratic on all five points.
for mode,z in j[keys[1]].items():
    x=np.linspace(0,1,5)
    curves=[]
    for k in ("mse_a","mse_b"):
        y=[z["scalar"][f"{a:.2f}"][k] for a in x]
        c=np.polyfit(x,y,2)
        check(np.polyval(c,x).tolist(),y)
        curves.append(c)
    for beta,r in z["geometric"].items():
        a=min(np.roots(curves[0]-[0,0,r["mse_a"]]))
        assert -1e-9<=a<=1
        print(mode,beta,"matched A",r["mse_a"],"scalar suppression",a,"B geometric/scalar",r["mse_b"],np.polyval(curves[1],a))

# Predict each family from the other two on the original grid.
rows=j[keys[2]]["rows"]
x=np.array([r["d_eff_emp"] for r in rows])
y=np.array([r["N_max_15pct"] for r in rows])
for family in sorted(set(r["family"] for r in rows)):
    test=np.array([r["family"]==family for r in rows])
    pred=np.polyval(np.polyfit(x[~test],y[~test],1),x[test])
    print(family,"held-out MAE linear vs constant",np.mean(abs(pred-y[test])),np.mean(abs(y[~test].mean()-y[test])))

# Consistent node frames make every valid route share the same true endpoint.
# In the second condition shortcuts learn the wrong sign with low observation noise.
code=src.replace("for u, v in clean_edges + bad_shortcuts:", """frames=np.linalg.qr(rng.normal(size=(n_nodes,d,d)))[0]
    for u, v in clean_edges + bad_shortcuts:""").replace("edges_true[(u, v)] = Q","Q=frames[v]@frames[u].T; edges_true[(u, v)] = Q").replace("bucket.append", "np.testing.assert_allclose(xg,frames[dst]@frames[src].T@x0,atol=1e-10); bucket.append")
for condition in ["noisy","wrong_sign"]:
    if condition=="wrong_sign":
        code=code.replace("noise = 0.65 if is_bad else 0.04","noise = 0.04; Q = -Q if is_bad else Q")
    reps=[run(code.replace("53004",str(seed)),fns[3]) for seed in range(55100,55130)]
    for name in ["shortest_path","quality_scored_path"]:
        print(condition,name,"mean error and bad rate",np.mean([[r[name]["mean_l2_err"],r[name]["bad_edge_rate"]] for r in reps],axis=0))
