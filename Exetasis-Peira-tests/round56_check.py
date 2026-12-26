"""python round56_check.py PATH_TO_EXETASIS_CHECKOUT (NumPy required)."""
import heapq, contextlib, hashlib, io, json, math, subprocess, sys, time
from typing import Any, Dict, List, Tuple
import numpy as np

rev = "cb119e2f964704bee76a4362e4b13c2bf8c7804a"
base = "runs_v3/research_round56/"
def git(*args):
    return subprocess.check_output(["git", "-C", sys.argv[1], *args])
def get(path):
    return git("show", rev + ":" + path)

raw = get(base + "results.json")
j = json.loads(raw)
assert git("rev-parse", rev+"^").decode().strip() == j["commit"] == "7adb19ac3ebf70d280ace6e178117d80acc4fff4"
digest = hashlib.sha256(raw).hexdigest()
assert digest == get(base+"MANIFEST.sha256").decode().split()[0] == "fa3098bf288785d580661202fc21987834174665e1a9c72fd1d4c0594b304ff5"
script = get("research_round56.py")
if hashlib.sha256(script).hexdigest() != j["script_sha256"] or j["script_sha256"] != "0be6ce1fc49c3e5d3d307eade6303fdec7fa22d2d4c7ff9c2dad1afe03d69016":
    raise ValueError("Unexpected source")
print("Verified parent, script and artifact", digest)
src = script.decode()
src = src[src.index("def _path_dis"):src.index("def main(")]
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

fns=["run_q1_autonomous_repair","run_q2_correction_durability","run_q3_overlapping_attractors","run_q4_budgeted_expansion"]
for i,fn in enumerate(fns,1):
    key,=[k for k in j if k.startswith(f"Q{i}_")]
    check(run(src,fn),j[key])
    print(key,"matched excluding runtime")

# Test the original unconditional edit on clean graphs.
for r in run(src.replace("theta = 0.5","theta = 0.0"),fns[0])["rows"]:
    print("clean graph probes, before, after",r["n_probes"],r["mean_D_before"],r["mean_D_after"])

# Separate noisy validation anchors for the candidate edge. Gold used for data and scoring only.
def trial(seed,theta):
    g=np.random.default_rng(seed)
    def unit(n):
        x=g.normal(size=(n,16))
        return x/np.linalg.norm(x,axis=1,keepdims=True)
    def q():
        return np.linalg.qr(g.normal(size=(16,16)))[0]
    gold=[q() for _ in range(4)]
    gold.append(gold[2]@gold[1]@gold[0]@gold[3].T)
    bad=g.integers(5)
    rot=np.eye(16)
    c,s=np.cos(theta),np.sin(theta)
    rot[:2,:2]=[[c,-s],[s,c]]
    edges=gold.copy()
    plane=q()
    edges[bad]=plane@rot@plane.T@gold[bad]
    x=unit(32)
    y=[x@m.T+.03*g.normal(size=x.shape)/4 for m in gold]
    loc=np.argmax([np.linalg.norm(t-x@m.T,axis=1).mean() for t,m in zip(y,edges)])
    u,_,v=np.linalg.svd(y[loc].T@x)
    candidate=u@v
    xv=unit(16)
    yv=xv@gold[loc].T+.03*g.normal(size=xv.shape)/4
    ratio=np.linalg.norm(yv-xv@candidate.T)/np.linalg.norm(yv-xv@edges[loc].T)
    accept=ratio<1
    strict=ratio**2<.8
    xt=unit(200)
    def loss():
        return np.linalg.norm(xt@(edges[2]@edges[1]@edges[0]-edges[4]@edges[3]).T,axis=1).mean()
    pre=loss()
    edges[loc]=candidate
    post=loss()
    return accept,pre,post,post if accept else pre,accept and post>pre,strict,post if strict else pre,strict and post>pre
for angle in (0,.03,.05,.1,.5):
    rows=[trial(i,angle) for i in range(59000,59300)]
    print("angle",angle,"accept, pre, always, validated, harmful per trial, strict accept, strict loss, strict harmful per trial",np.mean(rows,axis=0))

# Exact response on a unit key for 80k identical targets at angle arccos(c).
for c in (-1.,.01,.25,.5,.9):
    decay=(1-.003)**80000 if c>=0 else 1.
    y=decay*np.array([2/(1+1e-8)-1,0])+(1-decay)*np.array([c,np.sqrt(1-c*c)])
    print("proposed cosine",c,"locked final cosine",y[0]/np.linalg.norm(y))

# Score all three retrieval methods by the same top-1 criterion.
s=src.replace("ok_1step = ok_iter = spur = 0","direct = ok_1step = ok_iter = spur = 0").replace("x1 = _F(x0);","direct += int(np.argmax(M_mem@x0)==gt); x1 = _F(x0);").replace("elif best == gt:","if best == gt:").replace('"overlap_rho": rho,','"overlap_rho": rho, "direct":direct/n_trials,')
def scores(seed,exact):
    code=s.replace("56003",str(seed))
    if exact:
        code=code.replace("v = math.sqrt(rho) * base","v = math.sqrt(rho) * Q[:, -1]")
    return [[r[k] for k in ("direct","acc_1step","acc_iterative")] for r in run(code,fns[2])["rows"]]
for exact in (False,True):
    print("exact overlap",exact,"direct, one step, iterative at 0,.3,.6,.8",np.mean([scores(i,exact) for i in range(60000,60030)],axis=0))

# Revisit the original eight directions without relearning.
s=src.replace('"r_max": r_max,','"old":float(np.linalg.norm(Q[:,:8]-P_dyn@Q[:,:8],"fro")**2/8), "r_max": r_max,')
rows=[run(s.replace("56004",str(i)),fns[3]) for i in range(61000,61030)]
print("min original residual",min(r["old"] for r in rows))
print("mean fixed, dynamic, swaps, original residual",np.mean([[r[k] for k in ("fixed_mean_res","budgeted_dyn_mean_res","evictions_and_replacements","old")] for r in rows],axis=0))
