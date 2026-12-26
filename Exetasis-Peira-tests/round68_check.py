"""python round68_check.py PATH_TO_EXETASIS_CHECKOUT (NumPy required)."""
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


rev="2c7662eeb487acd89a052acc88ca902432991714"
def get(path):
    return git("show",rev+":"+path)
base="runs_v3/research_round68/"
raw=get(base+"results.json")
j=json.loads(raw)
script=get("research_round68.py")
assert git("rev-parse",rev+"^").decode().strip()==j["commit"]=="c10020543b94699add6f0b2ea440d990ff9e5ebf"
assert hashlib.sha256(raw).hexdigest()==get(base+"MANIFEST.sha256").decode().split()[0]=="d330875061648736928c5e9dd9baa78cf1803daf1e895784c943d7f9bd9a328a"
if not hashlib.sha256(script).hexdigest()==j["script_sha256"]=="ac33cf0511e61e083621f5463829fd7e329ba535e30e745ffa1bd63642a6d3cd":
    raise ValueError("source mismatch")
print("Verified parent, source, manifest and results",hashlib.sha256(raw).hexdigest())
src=script.decode()
src=src[src.index("def _norm_rows"):src.index("def main(")]
f1="run_q1_temp_participation"
f2="run_q2_content_vs_provenance"
f4="run_q4_factored_lowrank_exec"
peaks=[]
s=edit(src,"Pc = np.eye(d) * 0.5","""Pc = np.eye(d) * 0.5
                peaks.append(sum(a.nbytes for a in [*F_c,*P_c,E_c,Fc,Pc,Xb,Yb]))""")
r=run(s,f1)
print("Q1 local",r)
check(r,j["Q1_temp_participation_exact_bytes"])
print("Q1 matched",r,"simultaneous array lower bound",max(peaks))
g=run(src,f2)
check(g,j["Q2_content_vs_provenance"])
print("Q2 matched. High noise, sigma=.60")
for mode,grid in g.items():
    assert all(v["union_or_fallback"]==v["robust_adaptive"] for v in grid.values())
    print(mode,grid["sigma=0.60"])
print("Q3 artifact only, no encoder rerun")
for n,row in j["Q3_active_procrustes_doc_migration"]["by_n_align"].items():
    for v in row.values():
        assert v["R@1_hits"]==round(v["R@1"]*80)
    print(n,{k:v["R@1_hits"] for k,v in row.items()})
r=run(src,f4)
for a,b in zip(r["by_dim"],j["Q4_factored_lowrank_execution"]["by_dim"]):
    for k in ("d","rank","n_domains","dense_bytes","factored_bytes","compression_ratio"):
        check(a[k],b[k])
    assert a["max_abs_parity_diff"]<1e-5
    print("Q4 local",a)
# Paired schedules with randomized dwell, revisit order and burst lengths.
s=edit(src,"    xs = [rng.normal(size=d)]","""    tail = schedule[1:]
    rng.shuffle(tail)
    schedule = [schedule[0]] + [(name,int(rng.integers(4,26) if dom<0 else rng.integers(35,230)),dom) for name,_,dom in tail]
    ends=np.cumsum([b for _,b,_ in schedule])
    bursts=[(end-length,end) for end,(_,length,dom) in zip(ends,schedule) if dom<0]
    xs = [rng.normal(size=d)]""")
s=edit(s,"(200 <= br_t <= 212) or (860 <= br_t <= 875)","any(lo<=br_t<hi for lo,hi in bursts)")
env=dict(globals())
exec(s,env)
pairs=[]
for seed in range(968000,968100):
    x,y=[env["_run_q1_seed"](seed,m) for m in ("cusum_no_cand_serving","cusum_cand_serving")]
    assert x["prom"]==y["prom"] and x["disc"]==y["disc"]
    pairs.append([x["err"],y["err"]])
a,b=np.array(pairs).T
print("Q1 randomized n=100 baseline, candidate, wins, delta, bootstrap 95%, worst delta",a.mean(),b.mean(),sum(b<a),(b-a).mean(),env["_boot_ci_mean"](b-a),max(b-a))
# Probe whether coarse agreement across a large group is informative.
s=edit(src,"68200","968200")
s=edit(s,"c_adj = c_sim > 0.82","""core = (c_sim > 0.40).sum(axis=1) >= 6
                c_adj = (c_sim > 0.82) | (core[:,None] & core[None,:])""")
for bias in (.65,0.0):
    for variant,code in [("original",edit(src,"68200","968200")),("density",s)]:
        grid=run(edit(code,"bias = 0.65",f"bias = {bias}"),f2)
        print("Q2 fresh missing source bias",bias,variant,"content error by noise", [round(v["content_only"],4) for v in grid["missing_provenance"].values()])
# Median elapsed speed ratio across repeated runs at each rank.
for rank in [2,4,8,16]:
    code=edit(src,"r, K_doms = 4, 4",f"r, K_doms = {rank}, 4")
    code=edit(code,"for d in (16, 64, 256):","for d in (64, 128, 256):")
    rows=[run(code,f4)["by_dim"] for _ in range(5)]
    for group in zip(*rows):
        print("Q4 rank,d,compression,median speed ratio,max error",rank,group[0]["d"],round(group[0]["compression_ratio"],3),round(np.median([v["speedup_factored_vs_dense"] for v in group]),3),max(v["max_abs_parity_diff"] for v in group))
