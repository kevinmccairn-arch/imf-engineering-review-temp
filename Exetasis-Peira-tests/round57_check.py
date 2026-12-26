"""python round57_check.py PATH_TO_EXETASIS_CHECKOUT (NumPy required)."""
import heapq, contextlib, hashlib, io, json, math, subprocess, sys, time
from typing import Any, Dict, List, Tuple
import numpy as np

rev = "bb41352e6aa9e5bf369fb30b9b0881c0ee60e1a9"
base = "runs_v3/research_round57/"
def git(*args):
    return subprocess.check_output(["git", "-C", sys.argv[1], *args])
def get(path):
    return git("show", rev + ":" + path)

raw = get(base + "results.json")
j = json.loads(raw)
assert git("rev-parse", rev+"^").decode().strip() == j["commit"] == "cb119e2f964704bee76a4362e4b13c2bf8c7804a"
digest = hashlib.sha256(raw).hexdigest()
assert digest == get(base+"MANIFEST.sha256").decode().split()[0] == "6f953047990eaea73a04411d6f7df06aa98997411288ee718913cc418906a1b9"
script = get("research_round57.py")
if hashlib.sha256(script).hexdigest() != j["script_sha256"] or j["script_sha256"] != "5cdf55cac806e551ab5a88fa869022398f39dc8a4a5814553c53dfb5767fd0ca":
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

fns=["run_q1_repair_acceptance","run_q2_drift_protection","run_q3_unequal_overlap","run_q4_evicted_recovery"]
for i,fn in enumerate(fns,1):
    key,=[k for k in j if k.startswith(f"Q{i}_")]
    check(run(src,fn),j[key])
    print(key,"matched excluding runtime")


# Q1. Original gate, same genuine seeds, vary the size of the original fault.
for t in (0,.03,.05,.1,.5):
    print("fault",t,run(src.replace("d, theta = 16, 0.5",f"d, theta = 16, {t}"),fns[0])["confusion"]["genuine"])
# One clean candidate edge, but its proposals and the comparison path share an error.
s=src.replace("T2_cur = R_err @ T2_true","T2_cur = T2_true.copy(); T5 = (T3 @ R_err @ T2_true @ T1) @ T4.T")
s=s.replace("Y = X @ T2_true.T","Y = X @ (R_err @ T2_true).T")
print("clean edge, common error, original genuine proposal generator",run(s,fns[0])["confusion"]["genuine"])

# Q2. Closed form for the single-key recurrence with repeated constant targets.
for cosine,scale in [(.25,1),(.86,1),(.25,4)]:
    y=scale*np.array([cosine,np.sqrt(1-cosine**2)])
    decay=(1-.003)**80000 if y[0]>=.85 else 1.
    z=decay*np.array([1.,0.])+(1-decay)*y
    print("target cosine and norm",cosine,scale,"final cosine",z[0]/np.linalg.norm(z))

# Q3. Compare direct and iterated top-1 and twin score gaps on identical inputs.
s=src.replace("for rho_pair in (0.0, 0.3, 0.6, 0.8, 0.9):","samples=[]\n    for rho_pair in (0.9,):").replace("for _ in range(30):","raw=M_mem@x\n            for _ in range(30):").replace("ok = (best", """if gt>=4:
                samples.append([np.argmax(raw)==gt,best==gt,abs(raw[4]-raw[5]),abs(sims[4]-sims[5])])
            ok = (best""").replace('return {"d": d, "corruption": corr','return samples\n    return {"d": d, "corruption": corr')
for noise in [.35,.60]:
    a=np.vstack([run(s.replace("57003",str(i)).replace("0.35, 60",f"{noise}, 60"),fns[2]) for i in range(62000,62030)])
    print("noise",noise,"twin count",len(a),"direct/iterated top1",a[:,:2].mean(0),"median twin score gaps",np.median(a[:,2:],axis=0))

# Q4. Record payload excluding Python container overhead, then store FP16 on every push.
s=src.replace('"archive_count_end": len(archive),','"payload":sum(a.nbytes for a in archive), "archive_count_end":len(archive),')
print("original payload",run(s,fns[3]))
s=s.replace("archive.append(U_ar[:, ei].copy())","archive.append(U_ar[:, ei].astype(np.float16))").replace("av = archive.pop(bi)","av = archive.pop(bi).astype(float)")
print("FP16 rerun",run(s,fns[3]))
for steps in [0,2,3]:
    t=s.replace("p_ev >= 3",f"p_ev >= {steps}").replace("p_ar >= 2",f"p_ar >= {steps}").replace("p_ar >= 3",f"p_ar >= {steps}")
    if steps==0: t=s  # original asymmetric delays
    rows=[run(t.replace("57004",str(i)),fns[3]) for i in range(63000,63030)]
    for phase in ("overall_res","return_phase_600_800"):
        a=np.array([[r[phase][k] for k in ("evict_only","archive_backed")] for r in rows])
        ci=np.percentile(np.random.default_rng(57).choice(a[:,1]-a[:,0],(10000,30)).mean(1),[2.5,97.5])
        print("paired 95% CI archive minus eviction",ci)
        print(steps,phase,"evict/archive mean",a.mean(0),"archive wins",sum(a[:,1]<a[:,0]),"end payload range",min(r["payload"] for r in rows),max(r["payload"] for r in rows))
