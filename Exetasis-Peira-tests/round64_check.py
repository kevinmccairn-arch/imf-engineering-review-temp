"""python round64_check.py PATH_TO_EXETASIS_CHECKOUT (NumPy required)."""
import itertools, contextlib, hashlib, io, json, math, subprocess, sys, time
from typing import Any, Dict, List, Tuple
import numpy as np

rev = "7a506dca7cacb60bf8985c25ca92f7e45601dcb4"
base = "runs_v3/research_round64/"
def git(*args):
    return subprocess.check_output(["git", "-C", sys.argv[1], *args])
def get(path):
    return git("show", rev + ":" + path)

raw = get(base + "results.json")
j = json.loads(raw)
assert git("rev-parse", rev+"^").decode().strip() == j["commit"] == "d92bd4265c1b02b811d69d755fd909d81d1b9112"
digest = hashlib.sha256(raw).hexdigest()
assert digest == get(base+"MANIFEST.sha256").decode().split()[0] == "60e1c25c12bab7ab4f3630287990032befc8b5cb958713b8c32ac0d4cd647fe9"
script = get("research_round64.py")
if hashlib.sha256(script).hexdigest() != j["script_sha256"] or j["script_sha256"] != "ccdcf670387124b1bcf5c8ca55b2dff738df9d308651462cb32c91339439d07f":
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


def edit(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)

src=edit(src,"X_real, n_docs = _load_real_scifact_64d()","return syn_out")
fns=["run_q1_autonomous_migration_controller","run_q2_equal_peak_branching","run_q3_cluster_gls","run_q4_no_privileged_init"]
for i,fn in enumerate(fns,1):
    key,=[k for k in j if k.startswith(f"Q{i}_")]
    r=run(src,fn)
    expected=j[key]
    if i==1:
        expected=expected["synthetic_64d_shifted"]
        print("Q1 synthetic only. Rank-48 errors depend on null-space completion",r["passive_subspace"])
        for a in (r,expected):
            for k in ("core_err","rare_err"):
                a["passive_subspace"].pop(k)
    check(r,expected)
    print(key,"matched within stated scope")

# Stop at precisely the previously successful sample count.
print("Q1 boundary",run(edit(src,"seed=64110, budget_max=128","seed=64110, budget_max=102"),fns[0])["active"])
s=edit(src,"min(eb_sq, float(np.sum((y - F_cand @ x) ** 2)))","eb_sq")
print("Q2 incumbent",run(s,fns[1]))
s=edit(s,"eb_l.append(float(np.min(inst)))","eb_l.append(eb_sq)")
print("Q2 incumbent and routed comparator",run(s,fns[1]))
mix=edit(s,"errs_c.append(float(np.sqrt(eb_sq)))\n            else:", """w = float(np.exp(-np.clip(sum(ec_l)-sum(eb_l),-30,30)))
                pred = ((F_c[bm] + w*F_cand) @ x)/(1+w)
                errs_c.append(float(np.linalg.norm(y-pred)))
            else:""")
print("Q2 lagged exponential mixture",run(mix,fns[1]))

for label,code in [
    ("original",src),
    ("hidden provenance",edit(src,"clusters = _cluster_sources(srcs,", "clusters = _cluster_sources(np.eye(K),")),
    ("accurate shared provenance",edit(src,"srcs = rng.normal(size=(K, ds))","srcs = rng.normal(size=(K, ds)); srcs[:12] = srcs[0]")),
    ("higher threshold",edit(src,"_cluster_sources(srcs, cos_thr=0.55)","_cluster_sources(srcs, cos_thr=0.8)"))]:
    q=run(edit(code,"32, 8, 16, 100","32, 8, 16, 1000"),fns[2])
    for name,v in q.items():
        print("Q3",label,name,"clusters, equal, dedup, robust",*[round(v[k],5) for k in ("mean_n_clusters","naive_equal","cluster_dedup_avg","cluster_robust_gls")])

rows=[]
for seed in range(20):
    code=edit(src,"64400",str(880000+seed)).replace("64450 +",str(890000+100*seed)+" +")
    q=run(code,fns[3])
    warm=run(edit(code,"score, accept = 0.0, False","score, accept = s_unsup, s_unsup >= 0.0"),fns[3])
    rows.append([[q["pure_unsup"]["mean_fact_err"],b["cold_dynamic"]["mean_fact_err"],c["cold_dynamic"]["mean_fact_err"],b["cold_hybrid"]["mean_fact_err"],b["cold_hybrid"]["ep3_auc"]] for b,c in zip(q["by_p_label"],warm["by_p_label"])])
for pl,a in zip([.1,.25,.5],np.array(rows).transpose(1,0,2)):
    print("Q4",pl,"mean geometry,dyn,matched start dyn,hybrid,hybrid final AUC",a.mean(0),"hybrid beats geometry /20",sum(a[:,3]<a[:,0]),"beats matched /20",sum(a[:,3]<a[:,2]))

rows=[]
for seed in range(30):
    code=edit(src,"64100",str(900000+seed)).replace("64110",str(910000+seed))
    q=run(code,fns[0])
    rows.append([[q[m][k] for k in ("n_selected","migrated","dual_budget_ok","core_err","rare_err")] for m in ("passive_uniform","active")])
for mode,a in zip(["uniform","active"],np.array(rows).transpose(1,0,2)):
    print("Q1",mode,"30 pools mean selected, approved, dual pass, core, rare",a.mean(0),"deferred passing",sum((a[:,1]==0)&(a[:,2]==1)))
