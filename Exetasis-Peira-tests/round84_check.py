"""python round84_check.py PATH_TO_EXETASIS_CHECKOUT (NumPy required)."""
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
rev="e6d544701c7b0459a541c836cff6f0a0fe33c3a9"
def get(path):
    return git("show",rev+":"+path)
base="runs_v3/research_round84/"
raw=get(base+"results.json")
j=json.loads(raw)
assert git("rev-parse",rev+"^").decode().strip()==j["commit"]=="717bab8567fe10d7604f9509f8ffd836a941b91f"
assert hashlib.sha256(raw).hexdigest()==get(base+"MANIFEST.sha256").decode().split()[0]=="30468640d14e649692fbde536778950d60cb97e85872d9dd188358eaf424adf6"
script=get("research_round84.py")
assert hashlib.sha256(script).hexdigest()==j["script_sha256"]=="4bb2808cd4e34ed730d94f986c1f6875479c5c40c7a8eb4bb046a16394c964e4"
module=get("manifold_v1.py")
assert hashlib.sha256(module).hexdigest()=="7ade62aae9a0f158f0b9d24e24a9704aa1b87b95a2535c24cdb2c424bf011c3b"
print("Verified R84 parent, script, module, JSON and manifest")
m=types.ModuleType("manifold_v1")
sys.modules[m.__name__]=m
exec(module,m.__dict__)
from manifold_v1 import RollingIndexMigrator, TokenBucketAuditor, _norm_rows, _rls_update_f32, _subspace_iter_svd
src=script.decode()
src=src[src.index("def _paired_boot_ci"):src.index("def _multi_qrel_mrr_arr")]
def stable(x):
    return {k:stable(v) for k,v in x.items() if not k.endswith("_us")} if isinstance(x,dict) else x

for key in ("Q1_autonomous_blend","Q2_generalized_dir_recall","Q3_fast_challenger"):
    a=run(src,"run_"+key.lower())
    check(stable(a),stable(j[key]))
    print(key,"matched excluding timing")
print("Q4 artifact/code review only")
# Change the final domain only. Keep the original decision procedure.
# An exact D0 restoration on a changed operator counts as an identity error.
variants=edit(src,'    elif scen.startswith("decoy_str_"):', '''    elif scen.startswith("decoy_mix_"):
        u,_,v=op_UV[0]
        ops[4]=ops[0]+float(scen.split("_")[-1])*np.outer(u[:,0],v[:,1])
    elif scen == "decoy_rotation":
        u,s,v=op_UV[0]
        angle=0.25
        c,b=math.cos(angle),math.sin(angle)
        rot=np.array([[c,-b],[b,c]],dtype=np.float32)
        ops[4]=(u@rot*s)@v.T
    elif scen.startswith("decoy_str_"):''')
# Candidate extension: estimate the full projected residual map.
# Threshold fixed at half the nominal 0.35 weak singular value.
extension=edit(variants,"    return True\n\n\ndef _eval_q2_dir",'''    Z=X_m@V_s
    E=R_m@U_s
    B,_,rank,_=np.linalg.lstsq(Z,E,rcond=None)
    return rank==len(sv) and np.linalg.norm(B,ord=2)<0.175


def _eval_q2_dir''')
print("R84 / additional matrix gate. Each pair gives D0 restores and wrong switches per 100 streams.")
for sc in ["clean","n08","n15","decoy_random_dir","decoy_str_0.3","decoy_mix_0.3","decoy_rotation","decoy_mix_0.1"]:
    cells=[]
    for method in [variants,extension]:
        scope=dict(globals())
        exec(method,scope)
        rows=[scope["_eval_q2_dir"](s,sc,"all_dir") for s in range(85100,85200)]
        cells.append(np.sum(rows,axis=0).tolist())
    print(sc,cells)
# Fresh streams, fixed 10% read vs auto. Compare to a seed-specific
# constant matching the mean auto weight as a retrospective diagnostic.
blend=edit(src,"84100, 84100 + n_seeds","85700, 85700 + n_seeds")
blend=edit(blend,"n_seeds = 20\n    weights","n_seeds = 60\n    weights")
blend=edit(blend,'weights = ("w=0.00",','weights = ("w=0.10","w=0.00",')
blend=edit(blend,"                served_errs = []","                served_errs = []; terms = []")
blend=edit(blend,"                            auto_ws.append(w_use)",'''                            auto_ws.append(w_use)
                            terms.append((w_use,mem[fid]-ev["truth"],prov[fid][1]-mem[fid]))''')
blend=edit(blend,"                res[w_key].append(float(np.mean(served_errs)))",'''                res[w_key].append(float(np.mean(served_errs)))
                if terms:
                    wbar=np.mean([a for a,b,c in terms])
                    delta=sum(np.sum((b+a*c)**2)-np.sum((b+wbar*c)**2) for a,b,c in terms)/n_events
                    timing.setdefault((shift_p,bias_s),[]).append(delta)''')
blend=edit(blend,'        summary = {k:', '''        paired[(shift_p,bias_s)] = res
        summary = {k:''')
timing={}; paired={}
run(blend,"run_q1_autonomous_blend")
print("60 paired streams per regime, mean squared L2; bootstrap auto minus fixed .10 and minus retrospective per-run mean")
for regime,values in paired.items():
    print(regime,{k:round(np.mean(v),5) for k,v in values.items()})
    for diff in [np.subtract(values["causal_auto"],values["w=0.10"]),np.asarray(timing[regime])]:
        rng=np.random.default_rng(85800)
        print(round(diff.mean(),6),np.quantile(rng.choice(diff,size=(5000,len(diff))).mean(1),[.025,.975]).round(6).tolist())
