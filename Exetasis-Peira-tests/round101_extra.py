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

parent="376e70bfce05bbe024406151124ee8704e052893"
rev="13aa344a80689128a681681c491add9acd527156"
expected="7f34b64e6eb830860ac6e014d71479e46323e18fabff883dd68b5665880c3bcf"
n=101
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
def change(text,x,y):
    assert text.count(x)==1,x
    return text.replace(x,y)
def interval(values):
    g=np.random.default_rng(101224)
    return np.quantile(g.choice(values,(10000,len(values))).mean(axis=1),[.025,.975]).round(6).tolist()

# Same truth, verification windows, queries and noise draws as R101.
# Reuse only completed verification windows for fitting from tick 1.
def retrieval(lag):
    code=change(src,"        steps = []","        past=[]\n        steps = []")
    code=change(code,"            D_cand = _fit_procrustes(Xf, Yf)","""            if lag:
                if t<lag:
                    # Initial QA is the regime before the first observation.
                    Yf=Yf-Xf@D_src.T+Xf@QA.T
                else:
                    Xf,Yf=past[t-lag]
            D_cand = _fit_procrustes(Xf, Yf)""")
    code=change(code,"            ok = bool(pooled_T","            past.append((Xe,Ye))\n            ok = bool(pooled_T")
    code=change(code,'        k_pass = sum(g_passes)','        pass_log.append(g_passes)\n        k_pass = sum(g_passes)')
    code=change(code,'    out: Dict[str, Any] = {"thr_recal_n64": thr}', '    stats.update(agg)\n    out: Dict[str, Any] = {"thr_recal_n64": thr}')
    env=execute(code)
    env.update(stats={},pass_log=[],lag=lag)
    with contextlib.redirect_stdout(io.StringIO()):
        answer=env["run_q2_pre_feedback_retrieval"]()
    if lag==0:
        compare(answer,j["Q2_pre_feedback_retrieval"])
    print("lag (0=original)",lag,"admitted windows",np.sum(env["pass_log"]))
    for arm in ("gate_enabled","gate_disabled","random_exact_count","feedback_only"):
        row=answer[arm]
        print(arm,"served, rank, useful, harmful",round(row["mean_served_mse"],6),round(row["mean_noisy_q_rank"],4),row["useful"],row["harmful"])
    for key in ("served","rank"):
        delta=np.array(env["stats"]["gate_enabled"][key])-env["stats"]["gate_disabled"][key]
        print("paired gate minus disabled",key,delta.mean(),interval(delta))
for lag in (0,1,3):
    retrieval(lag)

# Reference-row test: a chain of three near-equal unit vectors.
a=np.array([0.,8e-6,16e-6])
X=np.column_stack([np.cos(a),np.sin(a)])
for order in ([0,1,2],[1,0,2],[2,1,0]):
    try:
        print(order,grouped_T(np.ones((3,2)),X[order],np.zeros(3,int)))
    except ValueError:
        print(order,"rejected")

# Feedback delay: compare the blend evaluated at audit time with scoring
# the exact global/local predictions recorded at request time.
for snapshot in (False,True):
    code=change(src,'        out[mode] = {"balanced_hot_mse"', '        rows[mode]=np.array([eh,er])\n        out[mode] = {"balanced_hot_mse"')
    if snapshot:
        code=change(code,"_, p_fid, p_vid, p_tgt = pending.popleft()","_, p_fid, p_vid, p_tgt, wg_b, wl_b = pending.popleft()")
        code=change(code,"wg_b = glob.current_weight()","pass")
        code=change(code,"wl_b = locs[p_fid].current_weight()","pass")
        code=change(code,"pending.append((t + delay, fid, t, truth))","pending.append((t + delay, fid, t, truth, wg, wl))")
    env=execute(code)
    env["rows"]={}
    with contextlib.redirect_stdout(io.StringIO()):
        answer=env["run_q4_balanced_reliability_freq"]()
    if not snapshot:
        compare(answer,j["Q4_balanced_reliability_freq"])
    rows=env["rows"]
    print("prediction-time snapshot",snapshot,answer["adaptive_loss_blend"])
    for ref in ("pooled_50","count_weighted","local"):
        for name,delta in zip(("hot","rare"),rows["adaptive_loss_blend"]-rows[ref]):
            print("blend minus",ref,name,round(delta.mean(),6),interval(delta))
