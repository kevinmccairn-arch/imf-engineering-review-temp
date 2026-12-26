"""python round75_check.py PATH_TO_EXETASIS_CHECKOUT (NumPy required)."""
from pathlib import Path
import contextlib, hashlib, io, json, math, subprocess, sys, time
from typing import Any, Dict, List, Tuple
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


rev="3e6e2b903437d13938432f4cee4a09b2d5652e54"
def get(path):
    return git("show",rev+":"+path)
base="runs_v3/research_round75/"
raw=get(base+"results.json")
j=json.loads(raw)
script=get("research_round75.py")
assert git("rev-parse",rev+"^").decode().strip()==j["commit"]=="9b45cd2f22a5d31e84a2541a57b14fd4235e4607"
assert hashlib.sha256(raw).hexdigest()==get(base+"MANIFEST.sha256").decode().split()[0]=="65327d2a2e72f2a916f4850e8b12546e6e630ef856c454cd36fffc8018bbfc0e"
if not hashlib.sha256(script).hexdigest()==j["script_sha256"]=="928bd3571658742618458aacd010ed41705850010636653849c29222928670d1":
    raise ValueError("source mismatch")
print("Verified parent, source, manifest and results",hashlib.sha256(raw).hexdigest())
src=script.decode()
src=src[src.index("def _norm_rows"):src.index("def main(")]
for fn in ["run_q1_achievable_promotion","run_q2_causal_historical_recall","run_q4_matrix_free_lowrank","run_q5_arrival_patterns"]:
    key,=[k for k in j if k.startswith(fn.split("_")[1].upper()+"_")]
    a=run(src,fn)
    if fn.startswith("run_q4"):
        for x,y in zip(a["by_dim"],j[key]["by_dim"]):
            print("Local factor replay",x)
            x.pop("us_per_step")
            y.pop("us_per_step")
    check(a,j[key])
    print(key,"matched deterministic fields")
q=j["Q3_nfcorpus_cumulative_migration"]
print("Artifact only. No encoder rerun.",q["n_corpus"],q["n_queries"])
for v in q["cumulative_sweep"]:
    print(v["f_mig"],v["n_migrated"],[round(v[m]["R@1"]*80) for m in ("uncal","global_fixed_zscore")])

def namespace(code):
    e=dict(globals())
    exec(code,e)
    return e

# Track actual stored identities and delays. Check whether pending matches block confirmation.
s=src[src.index("def _gen_regime"):src.index("def _ret_metrics")]
s=src[:src.index("def _gen_regime")]+s[s.index("def _gen_regime"):s.index("def _run_q1")]+s[s.index("def _run_q2_causal_lru"):]
s=edit(s,"    hits = 0; false_hits = 0","    hits = 0; false_hits = 0; initial = None; events=[]; interrupted=0")
s=edit(s,"                cache.append((cur_U, cur_V))\n                if len(cache)", "                if initial is None: initial=cur_U\n                cache.append((cur_U, cur_V))\n                if len(cache)")
s=edit(s,"                hits += 1","                events.append((t,cu is initial))\n                    hits += 1")
s=edit(s,"            temp_active = True; temp_steps = 0","            interrupted += int(pending_ci>=0)\n            temp_active = True; temp_steps = 0")
s=edit(s,'"hits": hits,','"events":events,"interruptions":interrupted,"hits": hits,')
pending=edit(s,"if (not temp_active) and t >= 20","if pending_ci < 0 and (not temp_active) and t >= 20")
for start,count in [(75200,20),(975000,80),(976000,100)]:
    for reg in ("historical_recall","long_domains"):
        for name,code in [("original",s),("wait_one",pending),("wait_tight",edit(pending,"ce < 1.5 * tau_err","ce < 0.5 * tau_err"))]:
            if start==976000 and name=="wait_one": continue
            fn=namespace(code)["_run_q2_causal_lru"]
            rows=[fn(i,reg,True) for i in range(start,start+count)]
            correct=[any(t>=960 and first and reg=="historical_recall" for t,first in x["events"]) for x in rows]
            print("Q2",start,count,reg,name,"hits, correct runs, interruptions, first, next15, overall",
                sum(x["hits"] for x in rows),sum(correct),sum(x["interruptions"] for x in rows),
                *[round(float(np.mean([x[k] for x in rows])),6) for k in ("first_return_err","next_15_err","all_err")])

# Change the last 16 coordinate scales before normalization.
for scale in (1.,.25,.1):
    code=edit(src,"X = _norm_rows(rng.normal(size=(dwell, d)).astype(np.float32))",f"X = rng.normal(size=(dwell,d)).astype(np.float32); X[:,-16:] *= {scale}; X=_norm_rows(X)")
    for name,rule in [("trace","temp_steps >= d and mean_var < tau_P"),("fixed105","temp_steps >= 105")]:
        fn=namespace(edit(code,"temp_steps >= d and mean_var < tau_P",rule))["_run_q1"]
        rows=[fn(i,1.5) for i in range(975100,975120)]
        print("Q1 scale",scale,name,"mean steps, non-timeout fraction, all, late",*[round(float(np.mean([v[k] for v in rows])),6) for k in ("mean_prom_steps","pct_fired_by_P","all_err","late_err")])

# Paired same-stream accuracy. Keep target generation outside learners.
rls=namespace(src)["_rls_update_f32"]
for d in (64,128,256,384):
    metrics=[]
    for seed in range(5):
        rng=np.random.default_rng(75400+d+seed*1000)
        u,v=[np.linalg.qr(rng.normal(size=(d,8)))[0].astype(np.float32) for _ in range(2)]
        x=rng.normal(size=(4*d,d)).astype(np.float32)
        x/=np.linalg.norm(x,axis=1,keepdims=True)+1e-8
        y=x@(u@v.T).T+.01*rng.normal(size=x.shape).astype(np.float32)/math.sqrt(d)
        U,V=[(.05*rng.normal(size=(d,16))).astype(np.float32) for _ in range(2)]
        F=np.zeros((d,d),np.float32); P=np.eye(d,dtype=np.float32)*100
        errors=[]
        for a,b in zip(x,y):
            vx=V.T@a
            err=U@vx-b
            errors.append([np.linalg.norm(b),np.linalg.norm(F@a-b),np.linalg.norm(err)])
            F,P=rls(F,P,a,b)
            gu=np.outer(err,vx); gv=np.outer(a,U.T@err)
            U-=.65*gu; V-=.65*gv
        metrics.append(np.mean(errors[-40:],axis=0))
    print("Q4",d,"last 40 mean over five seeds zero/dense/factor",np.mean(metrics,0))
# Same nominal budget, variable arrival patterns.
rows=[]
for seed in range(975200,975220):
    out=run(edit(src,"75500",str(seed)),"run_q5_arrival_patterns")
    rows.append([[v["cap=5"]["gain_frac_vs_oracle"],v["cap=5"]["used"],int(v["cap=5"]["caught"].split("/")[0])] for v in out["patterns"].values()])
for k,a in zip(out["patterns"],np.array(rows).transpose(1,0,2)):
    print("Q5",k,"mean gain fraction, audits, biased caught",a.mean(0))
