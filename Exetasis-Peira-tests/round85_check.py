"""python round85_check.py PATH_TO_EXETASIS_CHECKOUT (NumPy required)."""
from pathlib import Path
import contextlib, hashlib, io, json, math, subprocess, sys, time
from typing import Optional, Set, Any, Dict, List, Tuple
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


import types
rev="82ab7567879ff70b609bacfaac5bef4b4b3c3585"
def get(path):
    return git("show",rev+":"+path)
base="runs_v3/research_round85/"
raw=get(base+"results.json")
j=json.loads(raw)
assert git("rev-parse",rev+"^").decode().strip()==j["commit"]=="e6d544701c7b0459a541c836cff6f0a0fe33c3a9"
assert hashlib.sha256(raw).hexdigest()==get(base+"MANIFEST.sha256").decode().split()[0]=="c20743df367a631f3076bfdfe8a4ec5ea9394f0832f46384d6ead55bb05c7393"
script=get("research_round85.py")
assert hashlib.sha256(script).hexdigest()==j["script_sha256"]=="083bc7ff5163a0e3f991d20cc928f9158db01440c69190c5e9d45c03a7fcefed"
module=get("manifold_v1.py")
assert hashlib.sha256(module).hexdigest()=="7ade62aae9a0f158f0b9d24e24a9704aa1b87b95a2535c24cdb2c424bf011c3b"
print("Verified R85 parent, script, module, JSON and manifest")
m=types.ModuleType("manifold_v1")
sys.modules[m.__name__]=m
exec(module,m.__dict__)
from manifold_v1 import RollingIndexMigrator, TokenBucketAuditor, _norm_rows, _rls_update_f32, _subspace_iter_svd
src=script.decode()
src=src[src.index("def _paired_boot_ci"):src.index("def _multi_qrel_mrr_arr")]
def stable(x):
    return {k:stable(v) for k,v in x.items() if k not in ("tm_peak_bytes_max","max_step_us_worst")} if isinstance(x,dict) else x

import tracemalloc
for key in ("Q1_matrix_recall","Q2_regime_switching_blend","Q3_combined_challenger"):
    a=run(src,"run_"+key.lower())
    check(stable(a),stable(j[key]))
    print(key,"matched excluding timing and allocator peaks")
print("Q4 artifact/code review only")

# Fresh paired seeds. Add one rank-one term without dropping old directions.
new=edit(src,'    elif scen == "coupling_0.30":','''    elif scen.startswith("outside"):
        U,_,V=op_UV[0]
        def complement(Q):
            a=rng.normal(size=d)
            a-=Q@(Q.T@a)
            return (a/np.linalg.norm(a)).astype(np.float32)
        u,v=complement(U),complement(V)
        if "input" in scen: u=U[:,0]
        if "output" in scen: v=V[:,0]
        ops[4]=ops[0]+float(scen.split("_")[-1])*np.outer(u,v)
        if "noisy" in scen: noise_s4=0.15
        if "medium" in scen: noise_s4=0.08
    elif scen == "coupling_0.30":''')
# Exploratory baseline. Isotropic residuals spread energy across directions.
new=edit(new,"    if not use_matrix:","""    if screen:
        sv_r=np.linalg.svd(R_m,compute_uv=False)
        if sv_r[0]/math.sqrt(len(R_m)) > floor and sv_r[0]**2 > 0.18*np.sum(sv_r**2):
            return False,False
    if not use_matrix:""")
env=dict(globals())
exec(new,env)
env["floor"]=0.
print("Per 100 streams, (D0 restores, wrong switches, abstentions), R85 / spectral screen")
for sc in ["clean","n08","n15","coupling_0.10","outside_input_0.30","outside_output_0.30",
           "outside_both_0.30","outside_both_0.10","outside_noisy_0.30"]:
    results=[]
    for flag in [False,True]:
        env["screen"]=flag
        results.append(np.sum([env["_eval_q1"](s,sc,True) for s in range(86000,86100)],0).tolist())
    print(sc,results)

# Record the original schedule, omit allocation tracing for this diagnostic.
events=[]
q3=src[src.index("def _run_rf_q3"):]
q3=edit(q3,"    tracemalloc.start()","    starts=[]; fit_times=[]")
q3=edit(q3,"                        c_phase = 1;", "                        starts.append(t); c_phase = 1;")
q3=edit(q3,"                        fits += 1;", "                        fit_times.append(t); fits += 1;")
q3=edit(q3,"    _, tm_peak = tracemalloc.get_traced_memory()","    events.append((mode,starts,fit_times)); tm_peak=0")
run(q3,"run_q3_combined_challenger")
for mode in ["periodic_64","early_only","combined"]:
    rows=[(a,b) for k,a,b in events if k==mode]
    print(mode,len(rows),"runs, early flags",sum(len(a) for a,b in rows),"fit schedules",len(set(tuple(b) for a,b in rows)))
    if mode=="combined":
        assert all(b==list(range(63,512,64)) for a,b in rows)
        print("All combined fit times",rows[0][1])

# Replay Q2 with the same generator and collect loss per phase.
phases={}
q2=src[:src.index("def _run_rf_q3")]
q2=edit(q2,"            res[pol].append(float(np.mean(served_errs)))","""            phases.setdefault(pol,[]).append(np.reshape(served_errs,(3,120)).mean(1))
            res[pol].append(float(np.mean(served_errs)))""")
check(run(q2,"run_q2_regime_switching_blend"),j["Q2_regime_switching_blend"])
print("Q2 mean served squared L2, stationary / drift / higher bias with prior shifts retained")
for policy,rows in phases.items():
    print(policy,np.mean(rows,axis=0).round(5).tolist())
print("Hedge minus fixed .50 paired 95% interval",
      env["_paired_boot_ci"](np.mean(phases["hedge_corrected"],axis=1),np.mean(phases["w=0.50"],axis=1)))

env["floor"]=.009

print("Per 100 streams, (D0 restores, wrong switches, abstentions), Fresh 86200-86299 R85 / spectral screen with .009 magnitude floor")
for sc in ["clean","n08","n15","coupling_0.10","outside_input_0.30","outside_output_0.30",
           "outside_both_0.30","outside_both_0.10","outside_medium_0.30","outside_noisy_0.30"]:
    results=[]
    for flag in [False,True]:
        env["screen"]=flag
        results.append(np.sum([env["_eval_q1"](s,sc,True) for s in range(86200,86300)],0).tolist())
    print(sc,results)
