"""python round73_74_check.py PATH_TO_EXETASIS_CHECKOUT (NumPy required)."""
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


parent="627381aa262cc4d4703078cba38a6e98ffa203d4"
pins=[
("18f0523da631b22da682f367c3b5270b5fac98e3","ae06987b4809344595d65beca7988c1b41335ae96464ddb3100ddbc074002ddd","102f9bdab58abccfbc737234cfe7a22926a963a5351dc2f9ae78770eeb9dae39"),
("9b45cd2f22a5d31e84a2541a57b14fd4235e4607","e5ce5ad203f6d0e7f98977e77e23cbec1cbbadabe2e5b2b5fff3e77968b68f2f","30e690bf6a657e3c072bcd6bffa57d7f0f991d6b0610a1e7afd70d21586e2719")]
for n,(rev,digest,codehash) in enumerate(pins,73):
    def get(path):
        return git("show",rev+":"+path)
    base=f"runs_v3/research_round{n}/"
    raw=get(base+"results.json")
    j=json.loads(raw)
    script=get(f"research_round{n}.py")
    assert git("rev-parse",rev+"^").decode().strip()==parent==j["commit"]
    assert hashlib.sha256(raw).hexdigest()==get(base+"MANIFEST.sha256").decode().split()[0]==digest
    if hashlib.sha256(script).hexdigest()!=codehash or codehash!=j["script_sha256"]:
        raise ValueError("source mismatch")
    print(n,"verified parent, script, result and manifest",digest)
    parent=rev
    src=script.decode()
    src=src[src.index("def _norm_rows"):src.index("def main(")]
    functions={73:["run_q12_regimes_and_memory","run_q3_noise_aware_audit"],
               74:["run_q12_forgetting_and_cache","run_q3_scaling_provisional","run_q4_causal_online_audit"]}[n]
    for fn in functions:
        key,=[k for k in j if k.startswith(fn.split("_")[1].upper()+"_")]
        a=run(src,fn)
        if fn=="run_q3_scaling_provisional":
            for x,y in zip(a["by_dim"],j[key]["by_dim"]):
                print("Local scaling",x)
                for k in ("dense_us_per_step","diag_us_per_step","speedup_diag_vs_dense"):
                    x.pop(k)
                    y.pop(k)
        check(a,j[key])
        print(n,key,"matched deterministic fields")
    if n==73:
        old=src
        print("Migration artifact only, no encoder rerun")
        for row in j["Q4_cumulative_migration"]["cumulative_sweep"]:
            print(row["f_mig"],row["n_migrated"],row["reverted"],[round(v["R@1"]*80) for v in row.values() if isinstance(v,dict)])
# Account for live QR arrays omitted by the subspace-iteration counter.
s=edit(old,"extra_bytes = int(Q.nbytes","extra_bytes = int(Z.nbytes + W.nbytes + _.nbytes + Q.nbytes")
env=dict(globals())
exec(s,env)
print("R73 extra named arrays included",max(env["_run_q1_seed"](seed,"long_domains","power_iter_96_rls")["peak_bytes"] for seed in range(73100,73120)))

# Keep pre-update loss even on cache hit. Track timing and promotion trigger.
s=edit(src,"errs[t] = best_ce","hits.append((t,hit_idx))")
s=edit(s,"    seg4_err = ","    stats.append(errs.copy())\n    seg4_err = ")
s=edit(s,"                Ud, Sd, Vtd = ","                triggers.append((temp_steps,mean_var))\n                Ud, Sd, Vtd = ")
hits=[]; stats=[]; triggers=[]
env=dict(globals())
exec(s,env)
def test(seeds,reg,adaptive,cache):
    stats.clear(); triggers.clear()
    counts=[]; delays=[]
    for seed in seeds:
        hits.clear()
        env["_run_q12"](seed,reg,adaptive,cache)
        counts.append(len(hits))
        if reg=="historical_recall":
            delays.extend(t-960 for t,idx in hits)
    a=np.array(stats)
    print(reg,adaptive,cache,"overall/final segment",a.mean(),a[:,4*(a.shape[1]//5):].mean(),
          "runs with hit",np.count_nonzero(counts),"hits",sum(counts),"trace<.35 / total",sum(x<.35 for t,x in triggers),len(triggers))
    if delays:
        print("hit offsets",delays,"first return error",a[:,960].mean(),"next 15",a[:,961:976].mean())
    return a
for reg in ("short_domains","long_domains","gradual_drift","historical_recall"):
    seeds=range(74100,74120)
    base=test(seeds,reg,False,False)
    adaptive=test(seeds,reg,True,False)
    cache=test(seeds,reg,True,True)
    print("Adaptive wins vs fixed",sum(adaptive.mean(1)<base.mean(1)))
    if reg=="historical_recall":
        assert np.allclose(cache[:,960],adaptive[:,960])
        print("No cache first return and next 15",adaptive[:,960].mean(),adaptive[:,961:976].mean())
        print("Cache delta CI",np.quantile(np.random.default_rng(777).choice((cache-adaptive)[:,960:].mean(1),(4000,20)).mean(1),[.025,.975]))
# Break the alternation without changing the 200 examples or score.
for shuffle in (False,True):
    code=edit(src,"        ka = int(round(budget * n_q))","        if shuffle: np.random.default_rng(i_seed+5000).shuffle(items)\n        ka = int(round(budget * n_q))")
    rows=[]
    for i_seed in range(974000,974030):
        a=run(edit(code,"74400",str(i_seed)),functions[-1])
        rows.append([[v["online_used"],int(v["online_bad_caught"].split("/")[0]),v["random_mse"],v["online_token_bucket_mse"],v["offline_oracle_mse"]] for v in a.values()])
    for noise,a in zip([.25,.60],np.array(rows).transpose(1,0,2)):
        used,caught,random,online,offline=a.mean(0)
        print("shuffle",shuffle,noise,"used/caught/precision, random/online/offline, gain fraction",used,caught,caught/used,random,online,offline,(random-online)/(random-offline))
# Scale observations with dimension to check convergence.
for steps in ("160","4*d"):
    code=edit(src,"T = 160","T = "+steps)
    code=edit(code,"rec = {","rec = {\n            'late_dense': float(np.mean(ed[-40:])), 'late_diag': float(np.mean(en[-40:])),")
    for v in run(code,functions[1])["by_dim"]:
        print("Scaling steps",steps,v["d"],"mean dense/diag, last 40 dense/diag",v["dense_err"],v["diag_err"],v["late_dense"],v["late_diag"])

# R73 promotion audit: separate the cap from the trace trigger.
tr=[]
s=edit(old,"            prom_steps.append(t)","            tr.append((temp_steps,mean_var))\n            prom_steps.append(t)")
env=dict(globals())
exec(s,env)
for reg in ("short_domains","long_domains","gradual_drift","historical_recall"):
    tr.clear()
    for seed in range(73100,73120):
        env["_run_q1_seed"](seed,reg,"autonomous_traceP_rls")
    a=np.array(tr)
    print("R73",reg,"count, trigger times, trace/d min, median, max",len(a),np.unique(a[:,0]),np.quantile(a[:,1],[0,.5,1]))
print("Unit-norm bound at cap",1/(.01+113/64))
