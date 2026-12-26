"""python round69_check.py PATH_TO_EXETASIS_CHECKOUT (NumPy required)."""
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


rev="3e78b5704e10341615dbf15d6c04595b47063122"
def get(path):
    return git("show",rev+":"+path)
base="runs_v3/research_round69/"
raw=get(base+"results.json")
j=json.loads(raw)
script=get("research_round69.py")
assert git("rev-parse",rev+"^").decode().strip()==j["commit"]=="2c7662eeb487acd89a052acc88ca902432991714"
assert hashlib.sha256(raw).hexdigest()==get(base+"MANIFEST.sha256").decode().split()[0]=="ba53ae5513a47975b87c5fe1070a8d758e55b31b627a7b991204607b893ebc29"
if not hashlib.sha256(script).hexdigest()==j["script_sha256"]=="1bc7ab04d895d5f8ff14e5ca65d00ce1c7f3c98c6fe74480105f8750747f9bbe":
    raise ValueError("source mismatch")
print("Verified parent, source, manifest and results",hashlib.sha256(raw).hexdigest())
src=script.decode()
src=src[src.index("def _norm_rows"):src.index("def main(")]
f1="run_q1_genuine_memory_limits"
f2="run_q2_accurate_vs_misinfo"
f4="run_q4_adaptive_lowrank_complexity"
s=edit(src,"    summary = {}","    records.update(res)\n    summary = {}")
records={}
r=run(s,f1)
print("Q1 local",r)
check(r,j["Q1_genuine_memory_limits_50seeds"])
env=dict(globals())
exec(src,env)
def compare(a,b):
    dif=np.array([x["err"]-y["err"] for x,y in zip(a,b)])
    print("mean diff, wins, 95% paired bootstrap",dif.mean(),sum(dif<0),env["_boot_ci_mean"](dif))
stream="cand_serving_streaming_rls"
batch="cand_serving_batch"
print("Streaming minus batch on published schedules")
compare(records[stream],records[batch])
# Count distinct arrays present during the out-of-place RLS update.
peaks=[]
s=edit(src,"                Fc, Pc = _rls_update(Fc, Pc, x, y, forget=0.99)\n                E_cand = lam", """                newF,newP = _rls_update(Fc, Pc, x, y, forget=0.99)
                peaks.append(sum(a.nbytes for a in [*F_c,*P_c,E_c,Fc,Pc,newF,newP]))
                Fc,Pc = newF,newP
                del newF,newP
                E_cand = lam""")
e=dict(globals())
exec(s,e)
check(e["_run_q1_seed"](69100,stream),records[stream][0])
print("Simultaneous F P E old and new candidate bytes",max(peaks))
# Vary order as well as durations, same starting domain, pair all modes.
s=edit(src,"    xs = [rng.normal(size=d)]","    tail=segs[1:]\n    rng.shuffle(tail)\n    segs[1:]=tail\n    xs = [rng.normal(size=d)]")
e=dict(globals())
exec(s,e)
fresh={m:[e["_run_q1_seed"](seed,m) for seed in range(969000,969050)] for m in [stream,batch,"no_cand_serving"]}
print("Random order 50 seeds", {m:np.mean([v["err"] for v in a]) for m,a in fresh.items()})
for m in [batch,"no_cand_serving"]:
    print("Streaming minus",m)
    compare(fresh[stream],fresh[m])

grid=run(src,f2)
check(grid,j["Q2_accurate_vs_misinfo_density_gls"])
print("Q2 matched, adding Round 68 grouping on same draws")
s=edit(src,"comps_c = _cc((on @ on.T) > 0.82)","""sim = on @ on.T
                core=(sim>0.40).sum(axis=1)>=6
                comps_c=_cc((sim>0.82)|(core[:,None]&core[None,:]))""")
extra=run(s,f2)
for k,rows in grid.items():
    for noise,v in rows.items():
        print(k,noise,"equal,hard,bandwidth,grouping",*(round(x,4) for x in [*v.values(),extra[k][noise]["hard_content_0.82"]]))
print("Q3 artifact only. No local encoder caches.")
for name,v in j["Q3_partial_migration_calibration"].items():
    if "R@1_hits" in v:
        assert round(v["R@1"]*80)==v["R@1_hits"]
        print(name,v["R@1_hits"],v["MRR"])
r=run(src,f4)
print("Q4 local",r)
check(r,j["Q4_adaptive_lowrank_complexity"])
for tau in [.04,.06,.08,.1]:
    s=edit(src,"tau_err = 0.08",f"tau_err = {tau}")
    runs=[run(edit(s,"69400",str(i)),f4) for i in range(970000,970030)]
    print("Q4 threshold",tau,"30 seeds average error, average bytes, worst peak, rank16 segments",
        np.mean([a["adaptive_mean_err"] for a in runs]),np.mean([a["adaptive_mean_bytes"] for a in runs]),
        max(262144+2048*max(a["adaptive_chosen_ranks"]) for a in runs),sum(a["adaptive_chosen_ranks"].count(16) for a in runs))
