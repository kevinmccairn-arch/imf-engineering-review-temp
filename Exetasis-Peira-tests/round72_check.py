"""python round72_check.py PATH_TO_EXETASIS_CHECKOUT (NumPy required)."""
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


rev="627381aa262cc4d4703078cba38a6e98ffa203d4"
def get(path):
    return git("show",rev+":"+path)
base="runs_v3/research_round72/"
raw=get(base+"results.json")
j=json.loads(raw)
script=get("research_round72.py")
assert git("rev-parse",rev+"^").decode().strip()==j["commit"]=="63057030290967c63f550002ac11e572d8e899f8"
assert hashlib.sha256(raw).hexdigest()==get(base+"MANIFEST.sha256").decode().split()[0]=="381810a39f2f4d7c02520b130d24cc54367e5e67bedd4a532a8a3dc138d5eb7e"
if not hashlib.sha256(script).hexdigest()==j["script_sha256"]=="8c678b3254298519e4b89ea2ebcd22a21ac228aa2aa47d37e8249f3c51dc4063":
    raise ValueError("source mismatch")
print("Verified parent, source, manifest and results",hashlib.sha256(raw).hexdigest())
src=script.decode()
src=src[src.index("def _norm_rows"):src.index("def main(")]
for fn,key in [("run_q12_promotion_and_e2e_bytes","Q12_promotion_and_e2e_bytes"),("run_q3_fixed_budget_audit","Q3_fixed_budget_audit")]:
    r=run(src,fn)
    check(r,j[key])
    print(key,"matched")
q=j["Q4_nested_out_of_shard_migration"]
print("Q4 artifact only. No encoder rerun. Reconstructed document assignments.")
rng=np.random.default_rng(72400)
n=q["n_corpus"]
prev=set()
for row in q["unseen_B_sweep"]:
    f=row["f_mig"]
    mask=set(rng.choice(n,size=round(f*n),replace=False)) if f else set()
    print(f,"size",len(mask),"previously migrated removed",len(prev-mask),"raw/calibrated hits",*[round(row[k]["R@1"]*80) for k in ("uncal","global_fixed_zscore")])
    prev=mask

def get_env(code):
    e=dict(globals())
    exec(code,e)
    return e
e=get_env(src)
win="r72_serving_only"
zero="r72_zero_window_rls_promote"
def trial(code,mode,length,start,count):
    f=get_env(code)["_run_q12_seed"]
    return np.array([[v[k] for k in ("all_err","switch_err","late_err","peak_e2e_bytes")] for v in
                     (f(seed,mode,length,True) for seed in range(start,start+count))])
def variant(steps,forget,init):
    return edit(src,"temp_steps >= 64",f"temp_steps >= {steps}").replace("forget=0.96",f"forget={forget}").replace("* 10.0\n","* "+str(init)+"\n")
for length in (120,144,168,192,240,320):
    a=trial(src,win,length,972000,12)
    b=trial(src,zero,length,972000,12)
    delta=b[:,0]-a[:,0]
    print("Q12 dwell",length,"window vs zero, zero wins, paired delta CI",a[:,0].mean(),b[:,0].mean(),sum(delta<0),e["_boot_ci_mean"](delta))
for pars in [(64,.96,10),(96,.96,10),(96,1.,10),(96,1.,100),(112,1.,100)]:
    code=variant(*pars)
    assert f"* {pars[2]}\n" in code
    print("Q12 exploratory",pars,"all/switch/late",trial(code,zero,240,972000,12).mean(0)[:3])
# Batch scoring permits audit selection on all 200 at once. Stress clean noise.
for noise in (.25,.60):
    code=edit(src,"0.25 * rng.normal(size=(K, d))",f"{noise} * rng.normal(size=(K, d))")
    rows=[run(edit(code,"72300",str(i)),"run_q3_fixed_budget_audit")["by_budget"] for i in range(972200,972220)]
    for group in zip(*rows):
        print("Q3 clean sigma",noise,"budget",group[0]["audit_budget_frac"],"mean random/pol/disp errors",
              [round(float(np.mean([v[k] for v in group])),4) for k in ("random_audit_mse","pol_ranked_mse","disp_ranked_mse")],
              "mean biased selected by dispersion",np.mean([int(v["disp_bad_caught"].split("/")[0]) for v in group]))

# Frozen after exploratory sweep. Same paired seeds across dwell conditions.
candidate=variant(96,1.,100)
for length in (120,144,168,192,240,320):
    a=trial(src,win,length,973000,20)
    b=trial(src,zero,length,973000,20)
    c=trial(candidate,zero,length,973000,20)
    print("Q12 fresh",length,"window/original/candidate",a[:,0].mean(),b[:,0].mean(),c[:,0].mean(),"switch,late,model peak",c[:,1].mean(),c[:,2].mean(),max(c[:,3]))
    for tag,ref in [("window",a),("original",b)]:
        gap=c[:,0]-ref[:,0]
        print(tag,"wins",sum(gap<0),"CI",e["_boot_ci_mean"](gap))
# Old SVD outputs remain bound until the replacement tuple is unpacked.
peaks=[]
code=edit(src[:src.index("def run_q12_promotion_and_e2e_bytes")],"            Ud, Sd, Vtd = np.linalg.svd(D_hat, full_matrices=False)", """            new = np.linalg.svd(D_hat, full_matrices=False)
            if "Ud" in locals():
                peaks.append(sum(v.nbytes for v in (F0,cur_U,cur_V,F_temp,P_temp,Ud,Sd,Vtd,*new)))
            Ud,Sd,Vtd=new
            del new""")
fn=get_env(code)["_run_q12_seed"]
for seed in range(72100,72120):
    check(fn(seed,zero),e["_run_q12_seed"](seed,zero))
print("Zero-window simultaneous old/new SVD array lower bound",max(peaks))
