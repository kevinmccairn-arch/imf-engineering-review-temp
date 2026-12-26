"""python round59_check.py PATH_TO_EXETASIS_CHECKOUT (NumPy required)."""
import heapq, contextlib, hashlib, io, json, math, subprocess, sys, time
from typing import Any, Dict, List, Tuple
import numpy as np

rev = "e7202783fbe61dc90fea33b707d87d527ee6cc52"
base = "runs_v3/research_round59/"
def git(*args):
    return subprocess.check_output(["git", "-C", sys.argv[1], *args])
def get(path):
    return git("show", rev + ":" + path)

raw = get(base + "results.json")
j = json.loads(raw)
assert git("rev-parse", rev+"^").decode().strip() == j["commit"] == "a0960a6981bfae9c95e888553fdc1afdc0c73caf"
digest = hashlib.sha256(raw).hexdigest()
assert digest == get(base+"MANIFEST.sha256").decode().split()[0] == "32184ac7a0574e9104c29b5dd1da0137eb47e04d1ff633b67caac3c4d7bf8ccb"
script = get("research_round59.py")
if hashlib.sha256(script).hexdigest() != j["script_sha256"] or j["script_sha256"] != "e42720dcb06336f0a0385ec3984a5a260c5428d4a2352f1d9935cbfe9443b15a":
    raise ValueError("Unexpected source")
print("Verified parent, script and artifact", digest)
src = script.decode()
src = src[src.index("def run_q1_r9_r17"):src.index("def main(")]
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


fns=["run_q1_r9_r17","run_q2_r14_r18","run_q3_r13_r15_r20","run_q4_r8_r12_r16"]
for i,fn in enumerate(fns,1):
    key,=[k for k in j if k.startswith(f"Q{i}_")]
    r=run(src,fn)
    if i==2:
        print("Q2 local",r,"published",j[key])
    else:
        check(r,j[key])
        print(key,"matched")

# Q1. Disagreement alone, then change only proposal ordering.
s=src.replace("U = 0.35 * R + 0.30 * D + 0.15 * Cc + 0.20 * A","U = D")
check(run(s,fns[0]),j["Q1_R9_R17_verified_correction"])
print("D alone matches every Q1 metric")
s=src.replace('("verified", "unverified", "corrupted")','("unverified", "verified", "corrupted")')
print("verified last within key",run(s,fns[0])["residual_only_R17"])

# Q2. Same source matrices across anchor counts. Include migration without compression.
s=src.replace("M_mig_imp = Q_hat @ M_imp","""M_mig_imp = Q_hat @ M_imp
    return [[np.linalg.norm((m-Q_mig@M_src)@k) for k in (k_rare,k_core)] for m in (Q_hat@M_src,M_mig_svd,M_mig_imp)]""")
for n in (48,64,96,128):
    a=np.array([run(s.replace("59002",str(seed)).replace("(48, d)",f"({n}, d)"),fns[1]) for seed in range(66000,66030)])
    print(n,"mean [rare, core] for uncompressed, SVD, weighted",a.mean(0),"rare wins",sum(a[:,2,0]<a[:,1,0]))

# Q3. Actually score every vector once, then mask to the candidate sets.
s=src.replace("n_disc = 2","ids=[]; n_disc = 2").replace('stats["integrated_r13_r15_r20"]["hits"]', '''scores=db.reshape(-1,d)@q
        def top(regions):
            sub=scores.reshape(n_reg,n_per)[regions]
            i,k=np.unravel_index(np.argmax(sub),sub.shape)
            return regions[i]*n_per+k
        full=np.argmax(scores)
        fixed=top(order[:1])
        adaptive=top(order[:breadth])
        target=gi*n_per+vi
        ids.append([hard,full==target,fixed==target,adaptive==target,fixed==full,adaptive==full])
        stats["integrated_r13_r15_r20"]["hits"]''').replace('return out\n','return np.array(ids)\n')
a=run(s,fns[2])
for label,mask in [("all",np.ones(len(a),bool)),("easy",~a[:,0]),("hard",a[:,0])]:
    print(label,mask.sum(),"source hits exhaustive/fixed/adaptive, exact agreement fixed/adaptive",a[mask,1:].sum(0))

# Q4. Same ridge fits, shared axes, new trajectories, known domain for local models.
s=src.replace("    P_dom = ", """    for i in (1,2):
        U_dom[i][:,:shared]=Q[:,:shared]
    P_dom = """).replace("    int_d1_d2 = ", """    losses=[]
    for m in range(3):
        states=[rng.normal(size=8)]
        for t in range(150):
            states.append(F_dom[m]@states[-1]+.04*rng.normal(size=8))
        z=np.array(states)@U_dom[m].T
        losses.append([np.linalg.norm(z[:-1]@f.T-z[1:],axis=1).mean() for f in (F_glob,F_hier[m])])
    return np.mean(losses,axis=0)
    int_d1_d2 = """)
for shared in (0,2,4,6):
    a=np.array([run(s.replace("59004",str(seed)),fns[3]) for seed in range(67000,67030)])
    print("shared axes",shared,"fresh global and known-domain errors",a.mean(0))

# Q2. Two valid orthogonal completions of the same rank-deficient fit.
s=src.replace("    y_rare_tgt = ", """    alt=Ua@np.diag([1.]*48+[-1.]*16)@Vta
    return np.linalg.matrix_rank(X_al),np.linalg.norm(X_al@(alt-Q_hat).T),np.linalg.norm(alt-Q_hat)
    y_rare_tgt = """)
print("anchor rank, difference on anchors, matrix difference",run(s,fns[1]))

# Q4. Estimate projectors from each training sequence. Hide domain at inference.
s=src.replace("    Xg = ", """    bases=[np.linalg.svd(seq[:-1],full_matrices=False)[2][:8] for seq in seqs]
    P_dom=[b.T@b for b in bases]
    Xg = """).replace("    int_d1_d2 = ", """    losses=[]
    for m in range(3):
        states=[rng.normal(size=8)]
        for t in range(150):
            states.append(F_dom[m]@states[-1]+.04*rng.normal(size=8))
        z=np.array(states)@U_dom[m].T
        x=z[:-1]+noise*rng.normal(size=(150,24))/np.sqrt(24)
        routes=np.argmax(np.stack([np.linalg.norm(x@p,axis=1) for p in P_dom]),axis=0)
        pred=np.stack([x@f.T for f in F_hier])[routes,np.arange(150)]
        losses.append([np.mean(routes==m)]+[np.linalg.norm(y-z[1:],axis=1).mean() for y in (x@F_glob.T,x@F_hier[m].T,pred)])
    return np.mean(losses,axis=0)
    int_d1_d2 = """).replace("    P_dom = [U @ U.T", """    for i in (1,2):
        U_dom[i][:,:shared]=Q[:,:shared]
    P_dom = [U @ U.T""")
for shared in (0,4,6,8):
    noise=.1
    a=np.array([run(s.replace("59004",str(seed)),fns[3]) for seed in range(67000,67030)])
    print("shared axes",shared,"noise",noise,"routing accuracy, global, known-domain, routed error",a.mean(0))
