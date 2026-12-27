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


# Compare the proposed 30% memory step with the incumbent, using only
# the verification window for a noisy least-squares estimate of the target.
for lag in (1,3):
    code=change(src,"        steps = []","        past=[]\n        split=[]\n        estimates=[]\n        steps = []")
    code=change(code,"            D_cand = _fit_procrustes(Xf, Yf)","""            if t<lag:
                Yf=Yf-Xf@D_src.T+Xf@QA.T
            else:
                Xf,Yf=past[t-lag]
            D_cand = _fit_procrustes(Xf, Yf)""")
    code=change(code,"            ok = bool(pooled_T","""            past.append((Xe,Ye))
            H=doc_X[:n_chg]@np.linalg.pinv(Xe)
            h1=doc_X[:n_chg]@np.linalg.pinv(Xe[:32])
            h2=doc_X[:n_chg]@np.linalg.pinv(Xe[32:])
            split.append((h1@Ye[:32],h2@Ye[32:],sigma*np.linalg.norm(h2,axis=1)/np.sqrt(d)))
            estimates.append((H@Ye,sigma*np.linalg.norm(H,axis=1)/np.sqrt(d)))
            ok = bool(pooled_T""")
    code=change(code,'arms = ("feedback_only", "forced_reject", "gate_disabled", "gate_enabled", "random_exact_count")','arms = ("gate_disabled","gate_enabled","gain","gain_margin","both","direct_fit","split_fit","split_gain")')
    code=change(code,"                    pm.stage(fid, 2 * t + 1, props[fid])","""                    yhat,se=estimates[t]
                    if arm in ("split_fit","split_gain"):
                        cand,yhat,se=split[t]
                        props=cand
                        acc=True
                    if arm=="direct_fit":
                        props=props.copy()
                        props[fid]=yhat[fid]
                        acc=True
                    if arm in ("gain","gain_margin","both","split_gain"):
                        delta=.3*(props[fid]-pm.mem[fid])
                        gain=2*delta@(yhat[fid]-pm.mem[fid])-delta@delta
                        margin=2*se[fid]*np.linalg.norm(delta)
                        acc=bool(gain>(1.645*margin if arm in ("gain_margin","split_gain") else 0))
                        if arm=="both":
                            acc=acc and g_ok
                    pm.stage(fid, 2 * t + 1, props[fid])""")
    code=change(code,'    out: Dict[str, Any] = {"thr_recal_n64": thr}', '    stats.update(agg)\n    out: Dict[str, Any] = {"thr_recal_n64": thr}')
    env=execute(code)
    env.update(stats={},lag=lag)
    print("lag",lag)
    env["run_q2_pre_feedback_retrieval"]()
    for policy in ("gain","gain_margin","both","direct_fit","split_gain"):
        for key in ("served","rank"):
            delta=np.array(env["stats"][policy][key])-env["stats"]["gate_enabled"][key]
            print(policy,"minus pooled",key,round(delta.mean(),6),interval(delta))
