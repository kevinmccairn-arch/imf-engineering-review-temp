"""python round60_check.py PATH_TO_EXETASIS_CHECKOUT (NumPy required)."""
import itertools, contextlib, hashlib, io, json, math, subprocess, sys, time
from typing import Any, Dict, List, Tuple
import numpy as np

rev = "5282fa2a2a98b2727a8dfc510dff196340b964f8"
base = "runs_v3/research_round60/"
def git(*args):
    return subprocess.check_output(["git", "-C", sys.argv[1], *args])
def get(path):
    return git("show", rev + ":" + path)

raw = get(base + "results.json")
j = json.loads(raw)
assert git("rev-parse", rev+"^").decode().strip() == j["commit"] == "e7202783fbe61dc90fea33b707d87d527ee6cc52"
digest = hashlib.sha256(raw).hexdigest()
assert digest == get(base+"MANIFEST.sha256").decode().split()[0] == "59d9739f496ce86daae968cd67cecb0bac0ea01f9dc4de03989b818974ec7622"
script = get("research_round60.py")
if hashlib.sha256(script).hexdigest() != j["script_sha256"] or j["script_sha256"] != "126bd312aa7acfad28ab9563407e35805bdda527ea7c064642dd168a75edfd2f":
    raise ValueError("Unexpected source")
print("Verified parent, script and artifact", digest)
src = script.decode()
src = src[src.index("def _best_perm_accuracy"):src.index("def main(")]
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
        np.testing.assert_allclose(a,b,atol=1e-8,rtol=1e-6)
    else:
        assert a==b


fns=["run_q1_overlapping_domains","run_q2_no_synthetic_indicators","run_q3_severe_noise","run_q4_budgeted_compression_migration"]
results=[]
for i,fn in enumerate(fns,1):
    key,=[k for k in j if k.startswith(f"Q{i}_")]
    r=run(src,fn)
    results.append(r)
    try:
        check(r,j[key])
        print(key,"matched")
    except AssertionError as err:
        print(key,"difference",str(err).strip()[:340])
    if i==1:
        for regime in r:
            for field,v in r[regime].items():
                if not np.isclose(v,j[key][regime][field]):print(regime,field,"published/local",j[key][regime][field],v)
    if i==4:
        for label,v in [("published",j[key]),("local",r)]:
            print(label,"budget/weight/rare reduction",[(a["core_budget_eps"],a["best_w"],round(a["rare_reduction_pct"],2)) for a in v["core_budget_table"]],v["dual_budget"])
print("complete",results[0]["complete_overlap"])
print("logistic",results[1]["modes"]["calibrated_R9_logistic"])

# Q1 compare all predictors on the same suffix, and freeze the learned models for switches.
s=src.replace("w[:-1] @ F_glob.T - w[1:]","w[6:-1] @ F_glob.T - w[7:]").replace("w[:-1] @ F_oracle[l].T - w[1:]","w[6:-1] @ F_oracle[l].T - w[7:]")
s=s.replace("    em_acc = ", """    return glob_test_err,np.mean(em_te_errs),oracle_test_err,_best_perm_accuracy(test_lbls,em_te_lbls),F_em,F_true,F_glob
    em_acc = """)
env=dict(globals())
exec(s,env)
def temporal(seed):
    gl,em,oracle,acc,models,truth,fg=env["_run_q1_regime"]("complete_overlap",seed)
    rng=np.random.default_rng(seed+10000)
    states=[rng.normal(size=16)]
    for t in range(900):
        states.append(truth[(t//30)%3]@states[-1]+.05*rng.normal(size=16))
    z=np.array(states)
    def errors(fs):
        return np.stack([np.linalg.norm(z[:-1]@f.T-z[1:],axis=1) for f in fs],axis=1)
    e=errors(models)
    idx=np.arange(6,900)
    losses=[gl,em,oracle,acc,errors([fg])[idx,0].mean(),errors(truth)[idx,(idx//30)%3].mean()]
    for h in [1,3,6]:
        choice=np.argmin(sum(e[idx-i]**2 for i in range(1,h+1)),axis=1)
        losses.append(e[idx,choice].mean())
    return losses
a=np.array([temporal(i) for i in [60102]+list(range(68000,68020))])
print("suffix global/em/oracle/accuracy then switching global/oracle/1/3/6")
print("source seed",a[0],"20 fresh seeds",a[1:].mean(0),"min accuracy",a[1:,3].min())

# Q2 change only test ages and source embeddings while retaining incorrect target and witnesses.
s=src.replace("    X_te, y_te, _ =", """    gen=np.random.default_rng(61101)
    for it in test_stream:
        if it["kind"] in ("stale_contradiction","echo_chamber_poison"):
            it["ages"]=gen.uniform(.5,6,size=3)
            it["srcs"]=gen.normal(size=(3,8))
    X_te, y_te, _ =""")
for model in ("calibrated_R9_logistic","unsupervised_U_geom"):
    print("fresh independent-looking false reports",model,run(s,fns[1])["modes"][model])

# Keep the fitted rule and threshold fixed, update discrepancy with the live memory.
def online(code):
    live=code.replace("            acc = bool(accept_fn(i, M))", """            acc = bool(accept_fn(i, M))
            if name == "calibrated_R9_logistic":
                features=_compute_real_signals(it["k"],it["y"],it["witnesses"],it["ages"],it["srcs"],M,P_sub)
                vec=np.array([features[f] for f in ("R","D","C","A","E")])
                acc=bool(((vec-mu)/sd)@w+b>=thr)""")
    scores=[]
    for seed in range(70000,70020):
        r=run(live.replace("60202",str(seed)),fns[1])["modes"]["calibrated_R9_logistic"]
        scores.append([int(r[k].split("/")[0]) for k in ("verified_accepted","bad_rejected")]+[r["target_err"]])
    print("online logistic across 20 test streams: mean valid accepted of 30, bad rejected of 90, target error",np.mean(scores,axis=0))
online(src)
online(s)
frozen=[]
for seed in range(70000,70020):
    row=run(src.replace("60202",str(seed)),fns[1])["modes"]["calibrated_R9_logistic"]
    frozen.append([int(row[k].split("/")[0]) for k in ("verified_accepted","bad_rejected")]+[row["target_err"]])
print("paired frozen baseline",np.mean(frozen,axis=0))
# Q3 compare actual returned IDs, distinct from recovery of the source item.
s=src.replace("        stats = {m:", "        same=0; stats = {m:").replace("            stats[\"adaptive_margin_r20\"][\"reg_hit\"]", "            same+=int(ga==idx_ex)\n            stats[\"adaptive_margin_r20\"][\"reg_hit\"]").replace("        entry = {}","        entry = {'same':same}")
for sig,v in run(s,fns[2])["by_sigma"].items():
    print("sigma",sig,"exact agreement, exhaustive/adaptive source hits of 120",v["same"],*[round(v[k]["top1_nn_recall"]*120) for k in ("exhaustive","adaptive_margin_r20")],"squared L2",*[v[k]["recon_mse"] for k in ("exhaustive","adaptive_margin_r20")])

# Q4 repeat the dual constraint search, bypass the unrelated weight sweep.
s=src.replace("np.linspace(0.0, 25.0, 251)","[0.]").replace("    for b in budget_table:", "    return _eval_M(M_src),min_k_unweighted,min_k_weighted\n    for b in budget_table:")
for n in (48,64,96,128):
    rows=[run(s.replace("(48, d)",f"({n}, d)").replace("60400",str(seed)),fns[3]) for seed in range(69000,69020)]
    print("anchors",n,"median uncompressed rare/core",np.median([r[0] for r in rows],axis=0))
    for i in (1,2):
        print("min rank",["","unweighted","w12"][i],[r[i]["k"] if r[i] else None for r in rows])
