"""python round61_check.py PATH_TO_EXETASIS_CHECKOUT (NumPy required)."""
import itertools, contextlib, hashlib, io, json, math, subprocess, sys, time
from typing import Any, Dict, List, Tuple
import numpy as np

rev = "96f2a42ada3a6a8386aff08b4f0cc485cab77203"
base = "runs_v3/research_round61/"
def git(*args):
    return subprocess.check_output(["git", "-C", sys.argv[1], *args])
def get(path):
    return git("show", rev + ":" + path)

raw = get(base + "results.json")
j = json.loads(raw)
assert git("rev-parse", rev+"^").decode().strip() == j["commit"] == "5282fa2a2a98b2727a8dfc510dff196340b964f8"
digest = hashlib.sha256(raw).hexdigest()
assert digest == get(base+"MANIFEST.sha256").decode().split()[0] == "0579067d91b8325b024346a132ac8a62a5618067cb909b70900bd28fafc1dbaa"
script = get("research_round61.py")
if hashlib.sha256(script).hexdigest() != j["script_sha256"] or j["script_sha256"] != "2172ebe8b00e7e49e33aeeecfc86d32fc002efd9e176accb6ad3e3bc8e57e4ea":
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
        np.testing.assert_allclose(a,b,atol=1e-8,rtol=1e-6)
    else:
        assert a==b


fns=["run_q1_dynamic_calibration","run_q2_continuous_domain_discovery","run_q3_multi_observation","run_q4_full_rank_migration"]
for i,fn in enumerate(fns,1):
    key,=[k for k in j if k.startswith(f"Q{i}_")]
    r=run(src,fn)
    if i!=4:
        check(r,j[key])
        print(key,"matched excluding runtime")
    else:
        print("minimum standard configuration",r["min_feasible_std"])
        check(r["min_feasible_std"],j[key]["min_feasible_std"])
        for a,b in zip(r["sweep"],j[key]["sweep"]):
            for field in a["results_by_k"]["k=64"]:
                try:
                    check([x[field] for x in a["results_by_k"].values()],[x[field] for x in b["results_by_k"].values()])
                except AssertionError:
                    print("Q4 mismatch across rank grid",a["n_align"],field,"full rank local/published",a["results_by_k"]["k=64"][field],b["results_by_k"]["k=64"][field])
# Q1 paired streams, same generator but new keys, values and reports.
rows=[run(src.replace("61100",str(seed)),fns[0]) for seed in range(71000,71020)]
for m in rows[0]:
    print(m,"mean AUC, F1, fact error across 20 seeds",np.mean([[v[m][k+"_ep1_3"] for k in ("mean_auroc","mean_f1","mean_all_fact_err")] for v in rows],axis=0))

# Q2. Keep original schedule and evaluate entropy update veto separately.
s=src.replace("    main_res = _run_adaptive", "    return _run_adaptive(lam=decay,beta=4.,tau_new=tau_auto,min_novel_steps=16)\n    main_res = _run_adaptive")
for decay in (.5,.8):
    for veto in (True,False):
        code=s if veto else s.replace("H_t > 0.70 * max_H","False")
        rows=[run(code.replace("61200",str(seed)),fns[1]) for seed in range(72000,72020)]
        print("lambda",decay,"veto",veto,"mean error",np.mean([z["mean_pred_err"] for z in rows]),"count histogram",np.unique([z["n_domains_discovered"] for z in rows],return_counts=True),"four + both revisits",sum(z["n_domains_discovered"]==4 and z["d0_revisit_reused"] and z["d2_revisit_reused"] for z in rows))

# Q3. Use common draws for the independent and correlated observation experiments.
s=src.replace("Ks = [1, 2, 4, 8, 16]","Ks = [16]").replace("sigmas = [0.50, 0.75, 1.00, 1.50]","sigmas = [0.50]").replace("        k1 = sig_res", "        return sig_res['K=16']['adaptive_avg_r20']['top1_nn_recall']\n        k1 = sig_res").replace("sig * rng.normal(size=(K, d))","sig * (np.sqrt(1-rho)*rng.normal(size=(K,d))+np.sqrt(rho)*rng.normal(size=(1,d)))")
for rho in (0,.1,.25,.5):
    print("K16 sigma .5 rho",rho,"mean source recall",np.mean([run(s.replace("61300",str(seed)),fns[2]) for seed in range(73000,73010)]))

# Q4. Store actual migrated float32 factors. Test each rank through 24.
s=src.replace("    sweep = []","    audit=[]\n    sweep = []").replace("        row_k = {}", """        ranks=[]
        for rank in range(1,25):
            left=(Q_hat@(U[:,:rank]*S[:rank])).astype(np.float32)
            right=Vt[:rank].astype(np.float32)
            core=np.linalg.norm(left@(right@k_core)-y_core_tgt)
            rare=np.linalg.norm(left@(right@k_rare)-y_rare_tgt)
            if core<=tau_core and rare<=tau_rare:
                ranks.append((rank,left.nbytes+right.nbytes,core,rare))
        audit.append(ranks[0] if ranks else None)
        row_k = {}""").replace('    return {\n        "d": d,\n        "full_matrix_bytes_f32"', '    return audit\n    return {\n        "d": d,\n        "full_matrix_bytes_f32"')
print("first feasible rank, bytes, core, rare on original",run(s,fns[3]))
rows=[run(s.replace("61400",str(seed)).replace("61450 + n_al",str(seed+1000)+" + n_al"),fns[3]) for seed in range(74000,74020)]
for i,n in enumerate([48,64,96,128,256,512]):
    print(n,"minimum feasible ranks",[r[i][0] if r[i] else None for r in rows])

# Variable durations, shuffled unseen domains and two revisits. Score by actual segment ends.
decay=.5
s=src.replace("    main_res = _run_adaptive","    return _run_adaptive(lam=decay,beta=4.,tau_new=tau_auto,min_novel_steps=16)\n    main_res = _run_adaptive")
s=s.replace("    xs = [rng.normal", """    domains=[0]+list(rng.permutation([1,2,3]))
    domains+=list(rng.choice([x for x in domains if x!=domains[-1]],size=2,replace=False))
    schedule=[(m,int(rng.integers(low,high+1))) for m in domains]
    xs = [rng.normal""")
s=s.replace("        return {\n            \"lam\": lam", """        ends=np.cumsum([n for _,n in schedule])
        modes=[_mode(assigned[end-5:end]) for end in ends]
        ok=len(set(modes[:4]))==4 and all(modes[i]==modes[domains.index(domains[i])] for i in (4,5))
        return len(F_list),ok,np.mean(errs),np.mean(errs_single)
        return {
            "lam": lam""")
s=s[:s.index("        bd_mask =")]+s[s.index("        def _mode"):s.index("        d0_revisit_match =")]+s[s.index("        ends=np.cumsum"):]
for low,high in [(100,300),(40,80),(16,35)]:
    rows=np.array([run(s.replace("61200",str(seed)),fns[1]) for seed in range(75000,75020)])
    print("dwell",low,high,"count=4",sum(rows[:,0]==4),"four and correct late assignments",sum((rows[:,0]==4)&(rows[:,1]==1)),"adaptive/single",rows[:,2:].mean(0))
