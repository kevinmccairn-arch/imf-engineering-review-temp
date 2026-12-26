"""python round63_check.py PATH_TO_EXETASIS_CHECKOUT (NumPy required)."""
import itertools, contextlib, hashlib, io, json, math, subprocess, sys, time
from typing import Any, Dict, List, Tuple
import numpy as np

rev = "d92bd4265c1b02b811d69d755fd909d81d1b9112"
base = "runs_v3/research_round63/"
def git(*args):
    return subprocess.check_output(["git", "-C", sys.argv[1], *args])
def get(path):
    return git("show", rev + ":" + path)

raw = get(base + "results.json")
j = json.loads(raw)
assert git("rev-parse", rev+"^").decode().strip() == j["commit"] == "552ad53d21c9bba5214550c7d5e649281ded4fed"
digest = hashlib.sha256(raw).hexdigest()
assert digest == get(base+"MANIFEST.sha256").decode().split()[0] == "ccd126af49a5125a7ae4e3a0ed6cd04443283bbca0e8194017899acdd1732c30"
script = get("research_round63.py")
if hashlib.sha256(script).hexdigest() != j["script_sha256"] or j["script_sha256"] != "066bd7ceaf2dbd910e4b9c861e69d24c99190269053b6d301c8df636427bfa26":
    raise ValueError("Unexpected source")
print("Verified parent, script and artifact", digest)
src = script.decode()
src = src[src.index("def _auroc"):src.index("def main(")]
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
        np.testing.assert_allclose(a,b,atol=1e-8,rtol=1e-5)
    else:
        assert a==b


fns=["run_q1_equal_storage_branching","run_q2_hybrid_recal","run_q3_covariance_weighted_gls","run_q4_migration_boundaries"]
for i,fn in enumerate(fns,1):
    key,=[k for k in j if k.startswith(f"Q{i}_")]
    r=run(src,fn)
    expected=j[key]
    if i==4:
        for name, rows in r["distributions"].items():
            if name=="subspace_shifted_48d":
                print("Rank deficient local percentiles", rows)
                for a,b in zip(rows,expected["distributions"][name]):
                    for k in ("core_p95","rare_p95"):
                        a.pop(k)
                        b.pop(k)
    check(r,expected)
    print(key,"matched (excluding rank-deficient percentiles for Q4)")

def edit(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)

s=edit(src,"min(eb_sq, float(np.sum((y - F_cand @ x) ** 2)))","eb_sq")
print("Q1 serving incumbent during evaluation",run(s,fns[0]))
s=edit(s,"eb_l.append(float(np.min(inst)))","eb_l.append(eb_sq)")
print("Q1 also comparing against routed incumbent",run(s,fns[0]))

rows=[]
for seed in range(20):
    s=edit(src,"63200",str(780000+seed)).replace("63250 +",str(790000+100*seed)+" +")
    q=run(s,fns[1])
    u=q["baselines"]["unsupervised_U_geom_live"]["mean_fact_err"]
    rows.append([[u,b["dynamic"]["mean_fact_err"],b["hybrid"]["mean_fact_err"],b["hybrid"]["ep3_auc"]] for b in q["by_p_label"]])
for pl,a in zip([.05,.1,.25,.5],np.array(rows).transpose(1,0,2)):
    print("Q2",pl,"mean unsup,dyn,hyb,final AUC",a.mean(0),"hybrid beats both /20",sum(a[:,2]<a[:,:2].min(1)))

# Downweight sources by count of similar provenance vectors, including self.
s=edit(src,'"naive_equal", "oracle_gls"', '"neighbors", "naive_equal", "oracle_gls"')
s=edit(s,'ws = {\n                "naive_equal"', '''inv = 1.0 / (C_src >= 0.8).sum(axis=1)
            ws = {
                "neighbors": inv / inv.sum(),
                "naive_equal"''')
for seed in (63300,800000):
    for name,v in run(edit(s,"63300",str(seed)),fns[2]).items():
        print("Q3",seed,name,"equal",v["naive_equal"]["mean_mse"],"neighbors",v["neighbors"])

s=src[:src.index("    dists = [")]+"""    dists = [
        ("isotropic_baseline",500,[80]),
        ("anisotropic_keys",500,[96,128]),
        ("heavy_tail_outliers",500,[80]),
        ("subspace_shifted_48d",100,[96]),
    ]
"""+src[src.index('    out: Dict[str, Any] = {"d": d'):]
s=edit(s,"63500 + dist_idx * 10000 + n_al * 300","900000 + dist_idx * 1000000 + n_al * 1000")
print("Q4 fresh trials fixed source",run(s,fns[3]))
s=edit(s,"X_al = rng_t.normal(size=(n_al, 48)) @ B_sub.T","""X_al = rng_t.normal(size=(n_al, 48)) @ B_sub.T
                    X_al[-16:] = np.linalg.svd(X_al[:-16],full_matrices=False)[2][48:]""")
s=s[:s.index("    dists = [")]+'    dists = [("subspace_shifted_48d",100,[96])]\n'+s[s.index('    out: Dict[str, Any] = {"d": d'):]
print("Q4 replace 16 of 96 with complement",run(s,fns[3]))
