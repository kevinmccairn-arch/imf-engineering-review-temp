"""python round70_check.py PATH_TO_EXETASIS_CHECKOUT (NumPy required)."""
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


rev="41af56d391c204bf1459367783999be1076a6ce5"
def get(path):
    return git("show",rev+":"+path)
base="runs_v3/research_round70/"
raw=get(base+"results.json")
j=json.loads(raw)
script=get("research_round70.py")
assert git("rev-parse",rev+"^").decode().strip()==j["commit"]=="3e78b5704e10341615dbf15d6c04595b47063122"
assert hashlib.sha256(raw).hexdigest()==get(base+"MANIFEST.sha256").decode().split()[0]=="ec260d22a8e590e184f708ea31bdf469043899157ec058eaa7a82c12dda06174"
if not hashlib.sha256(script).hexdigest()==j["script_sha256"]=="635aea287e89fe1f0052adfaf4d16155ae4eac6d7291c6fb7e30d66a23d86670":
    raise ValueError("source mismatch")
print("Verified parent, source, manifest and results",hashlib.sha256(raw).hexdigest())
src=script.decode()
src=src[src.index("def _norm_rows"):src.index("def main(")]
f1="run_q1_matched_rls_vs_batch"
f2="run_q2_consensus_vs_misinfo"
f4="run_q4_autonomous_rank_learning"
for name in [f1,f2,f4]:
    r=run(src,name)
    check(r,j[name[4:].replace("q","Q",1)])
    print(name,"matched")
# Carry the actual inverse Gram matrix into subsequent updates.
s=edit(src,"Pc = np.eye(d) / lam_match","Pc = np.linalg.inv(Xb.T @ Xb + lam_match * np.eye(d))")
s=edit(s,"    d_eq = ","    recorded.update(errs)\n    d_eq = ")
recorded={}
matched=run(s,f1)
print("Q1 corrected",matched)
batch=np.array(recorded["matched_batch_after16"])
delayed=np.array(recorded["matched_rls_after16"])
early=np.array(recorded["matched_rls_immediate"])
print("Maximum schedule discrepancy",abs(batch-delayed).max())
s=edit(s,"yk - F0 @ xk","yk - np.zeros_like(yk)")
run(s,f1)
zero=np.array(recorded["matched_rls_after16"])
env=dict(globals())
exec(src,env)
print("Q1 zero until 16",zero.mean(),"early minus zero", (early-zero).mean(),env["_boot_ci_mean"](early-zero),"wins",sum(early<zero))
print("Reported gap attributable to timing within RLS", (delayed-early).mean()/(j["Q1_matched_rls_vs_batch"]["modes"]["matched_batch_after16"]["err_mean"]-early.mean()))

# Same draws, replace transitive links with the original Round 68 audit grouping.
s=edit(src,"comps = _cc(sim > 0.35)","""core=(sim>0.40).sum(axis=1)>=6
    comps = _cc((sim>0.82)|(core[:,None]&core[None,:]))""")
alt=run(s,f2)
for k,rows in j["Q2_consensus_vs_misinfo"].items():
    for noise,v in rows.items():
        a=alt[k][noise]
        print("Q2",k,noise,"flag, equal, published gate, amended gate, grouping",*[round(z,4) for z in [v["polarized_rate"],v["naive_equal"],v["bimodal_gated_gls"],a["bimodal_gated_gls"],a["r68_group_0.35"]]])
for size in (4,8,11,12,14):
    code=edit(src,"70200","970200").replace("sig_e * rng.normal(size=(12, d))",f"sig_e * rng.normal(size=({size}, d))").replace("0.30 * rng.normal(size=(4, d))",f"0.30 * rng.normal(size=({16-size}, d))")
    code=edit(code,"                on = _norm_rows(obs)","                assert obs.shape==(16,d)\n                on = _norm_rows(obs)")
    code=edit(code,"for sig_e in (0.08, 0.25, 0.40, 0.60):","for sig_e in (0.08, 0.60):")
    grid=run(code,f2)
    for bias in ["bias=0.00","bias=0.65"]:
        for noise,v in grid[bias].items():
            print("Q2 fresh",size,bias,noise,"flag, equal, gate",*[round(v[z],4) for z in ("polarized_rate","naive_equal","bimodal_gated_gls")])

q=j["Q3_partial_migration_proportions"]
print("Q3 artifact only, 80 queries, no embedding rerun")
for row in q["sweep"]:
    print(row["f_mig"],{k:round(v["R@1"]*80) for k,v in row.items() if isinstance(v,dict)})
print("Calibration overhead",q["calibration_overhead_us_per_q"])

# Fixed rank controls keep the same error-triggered refit policy.
for rank in [None,2,4,8,16]:
    code=src if rank is None else edit(src,"cur_r = chosen_r",f"cur_r = {rank}")
    if rank is not None:
        code=edit(code,"\n    cur_r = 2",f"\n    cur_r = {rank}").replace("np.zeros((d, 2), dtype=np.float32)",f"np.zeros((d, {rank}), dtype=np.float32)")
    code=edit(code,"    dense_bytes = int(F0.nbytes * 2)","    traces.append((errs_auto,ranks_trace))\n    dense_bytes = int(F0.nbytes * 2)")
    traces=[]
    runs=[run(edit(code,"70400",str(i)),f4) for i in range(970400,970430)]
    losses=np.array([x[0] for x in traces]).reshape(30,5,240)
    ranks=np.array([x[1] for x in traces]).reshape(30,5,240)
    print("Q4",rank,"mean, first 100 per segment, final 140, mean bytes, steady rank agreement",losses.mean(),losses[:,:,:100].mean(),losses[:,:,100:].mean(),np.mean([r["autonomous_mean_bytes"] for r in runs]),np.mean(ranks[:,:,100:]==np.array([2,4,8,16,2])[None,:,None]))
    if rank is None:
        adaptive=losses.mean(axis=(1,2))
    else:
        delta=adaptive-losses.mean(axis=(1,2))
        print("adaptive minus fixed",rank,delta.mean(),env["_boot_ci_mean"](delta))

for window in (64,72,80,96,128):
    code=edit(src,"W_len = 96",f"W_len = {window}")
    runs=[run(edit(code,"70400",str(i)),f4) for i in range(970400,970430)]
    losses=np.array([a["autonomous_mean_err"] for a in runs])
    print("Q4 window, mean, min, max, mean factor bytes",window,losses.mean(),losses.min(),losses.max(),np.mean([a["autonomous_mean_bytes"] for a in runs]))
