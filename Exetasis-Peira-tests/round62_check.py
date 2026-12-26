"""python round62_check.py PATH_TO_EXETASIS_CHECKOUT (NumPy required)."""
import itertools, contextlib, hashlib, io, json, math, subprocess, sys, time
from typing import Any, Dict, List, Tuple
import numpy as np

rev = "552ad53d21c9bba5214550c7d5e649281ded4fed"
base = "runs_v3/research_round62/"
def git(*args):
    return subprocess.check_output(["git", "-C", sys.argv[1], *args])
def get(path):
    return git("show", rev + ":" + path)

raw = get(base + "results.json")
j = json.loads(raw)
assert git("rev-parse", rev+"^").decode().strip() == j["commit"] == "96f2a42ada3a6a8386aff08b4f0cc485cab77203"
digest = hashlib.sha256(raw).hexdigest()
assert digest == get(base+"MANIFEST.sha256").decode().split()[0] == "b1c492a1a24a1dc064dcd9f82c623412907aa02fc61a49c062c9bd2831bb8474"
script = get("research_round62.py")
if hashlib.sha256(script).hexdigest() != j["script_sha256"] or j["script_sha256"] != "125c58f92cef7b52a8afea433a6faebbae391e61482d8e4d80fb2cfbd880a8fb":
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


fns=["run_q1_cusum_reversible_branch","run_q2_delayed_incomplete_recal","run_q3_correlation_aware","run_q4_migration_reliability"]
for i,fn in enumerate(fns,1):
    key,=[k for k in j if k.startswith(f"Q{i}_")]
    r=run(src,fn)
    if i<4:
        check(r,j[key])
        print(key,"matched")
    else:
        for x,y in zip(r["table"],j[key]["table"]):
            try:
                check(x,y)
                print("matched migration",x["n_align"])
            except AssertionError:
                print("migration difference",x["n_align"],"rank 12 local/published",x["by_k"]["k=12"],y["by_k"]["k=12"])
        check(r["min_storage_by_p_fail"],j[key]["min_storage_by_p_fail"])

# Q1: retain promotion decisions, choose predictions only from earlier validation losses.
s=src.replace("min(err_base_sq, err_cand_sq)","err_cand_sq if sum(br_eval_cand_err)<sum(past_base) else err_base_sq").replace("br_eval_cand_err = []","br_eval_cand_err = []; past_base = []").replace("br_eval_base_err.append(float(np.min(inst)))","past_base.append(err_base_sq); br_eval_base_err.append(float(np.min(inst)))")
def branch(seed,code):
    x=run(code.replace("62100",str(seed)),fns[0])
    a=x["naive_spawn_r61"]; b=x["cusum_reversible_branch"]
    return [x["static_single_F_err"],a["mean_pred_err"],b["mean_pred_err"],a["permanent_domains"],b["permanent_domains"],b["burst_branches_discarded"]]
print("single/naive/causal errors, naive/branch counts, burst discards",branch(62100,s))
rows=np.array([branch(i,s) for i in range(76000,76020)])
print("Q1 20 fresh means",rows.mean(0),"branch beats naive",sum(rows[:,2]<rows[:,1]),"four models",sum(rows[:,4]==4))

# Keep both branch scoring and promotion comparison causal and match the baseline fit length.
fair=s.replace("br_eval_base_err.append(float(np.min(inst)))","br_eval_base_err.append(err_base_sq)").replace("len(novel_x) >= 10","len(novel_x) >= 16")
a=np.array([branch(i,fair) for i in range(76000,76020)])
print("16-transition baseline and causal promotion: means",a.mean(0),"branch wins",sum(a[:,2]<a[:,1]),"count four naive/branch",sum(a[:,3]==4),sum(a[:,4]==4))
# Q2: coverage and delay after the fully labelled warm-up.
s=src.replace("for delay in (0, 15, 30, 60):","for delay in (30,):").replace("for p_lbl in (1.00, 0.50, 0.25, 0.10):","for p_lbl in (0.25,):")
rows=[run(s.replace("62200",str(i)).replace("62250 + delay",str(i+1000)+" + delay"),fns[1]) for i in range(77000,77020)]
for m in ["static_R9_frozen","unsupervised_U_geom_live","dynamic"]:
    a=[r["delay_coverage_grid"][0] if m=="dynamic" else r["baselines"][m] for r in rows]
    print("Q2",m,"mean AUC, last AUC, last F1, mean fact error",np.mean([[z[k] for k in ["mean_auc","ep3_auc","ep3_f1","mean_fact_err"]] for z in a],axis=0))

# Q3: change which sources are reliable, retaining 12 related and 4 independent observations.
s=src.replace("for rho in (0.0, 0.3, 0.6, 0.85, 0.95):","for rho in ():")
for bias,noise in [(.65,.35),(.05,.65)]:
    code=s.replace("bias = 0.65",f"bias = {bias}").replace("0.35 * rng.normal(size=(4, d))",f"{noise} * rng.normal(size=(4, d))")
    a=[run(code.replace("62300",str(i)),fns[2])["heterogeneous_echo_12_plus_4"] for i in range(78000,78010)]
    print("Q3 shared bias, independent noise",bias,noise,"rows equal/weighted, columns recall/squared L2",np.mean([[[v["top1_nn_recall"],v["recon_mse"]] for v in z.values()] for z in a],axis=0))

# Q4: fixed primary configuration 80 anchors and rank 12. Also test rank 11 on the same trials.
def migrate(seed):
    g=np.random.default_rng(seed)
    q=lambda:np.linalg.qr(g.normal(size=(64,64)))[0]
    u,v=q(),q()
    m=(u[:,:12]*np.r_[np.linspace(10,5,8),.8,.7,.6,.5])@v[:,:12].T+.04*g.normal(size=(64,64))
    rot=q()
    x=g.normal(size=(80,64)); x/=np.linalg.norm(x,axis=1,keepdims=True)
    y=x@rot.T+.02*g.normal(size=x.shape)/8
    a,_,b=np.linalg.svd(y.T@x)
    l,w,r=np.linalg.svd(m)
    out=[]
    for k in (12,11):
        left=(a@b@(l[:,:k]*w[:k])).astype(np.float32)
        right=r[:k].astype(np.float32)
        assert left.nbytes+right.nbytes==512*k
        e=left@(right@v[:,:12].astype(np.float32))-(rot@m)@v[:,:12]
        out.append([np.linalg.norm(e[:,:8]),np.linalg.norm(e[:,8:])])
    return out
a=np.array([migrate(i) for i in range(79000,79500)])
for i,k in enumerate((12,11)):
    n=sum(np.any(a[:,i]>[2,.8],axis=1))
    print("Q4 rank",k,"failures",n,"of",len(a),"p95 core/rare",np.percentile(a[:,i],95,axis=0))
    if not n: print("individual one-sided 95% upper",1-.05**(1/len(a)))
