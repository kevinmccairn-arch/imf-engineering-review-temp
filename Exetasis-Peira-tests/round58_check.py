"""python round58_check.py PATH_TO_EXETASIS_CHECKOUT (NumPy required)."""
import heapq, contextlib, hashlib, io, json, math, subprocess, sys, time
from typing import Any, Dict, List, Tuple
import numpy as np

rev = "a0960a6981bfae9c95e888553fdc1afdc0c73caf"
base = "runs_v3/research_round58/"
def git(*args):
    return subprocess.check_output(["git", "-C", sys.argv[1], *args])
def get(path):
    return git("show", rev + ":" + path)

raw = get(base + "results.json")
j = json.loads(raw)
assert git("rev-parse", rev+"^").decode().strip() == j["commit"] == "bb41352e6aa9e5bf369fb30b9b0881c0ee60e1a9"
digest = hashlib.sha256(raw).hexdigest()
assert digest == get(base+"MANIFEST.sha256").decode().split()[0] == "99c425bfda3a8287f84f76077c8060027d2a6b08ee5d35fa3d7ab73ed4674fbf"
script = get("research_round58.py")
if hashlib.sha256(script).hexdigest() != j["script_sha256"] or j["script_sha256"] != "95c61f263469c35e7805fc8f992861252fa9ed1a68cdd2d347e59c8fa19f14d2":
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
            if k not in ("exhaustive_ms_per_q","routed_ms_per_q","speedup","auroc_residual_only"):
                check(a[k],b[k])
    elif isinstance(b,list):
        assert len(a)==len(b)
        for x,y in zip(a,b):
            check(x,y)
    elif isinstance(b,float):
        np.testing.assert_allclose(a,b,atol=1e-8,rtol=1e-6)
    else:
        assert a==b


names={8:"hierarchical",9:"uncertainty",12:"emergent_geometry",14:"compression",15:"addressing",16:"temporal_causal",18:"cross_manifold",20:"resource_aware"}
def test(i,s=src):
    return run(s,f"run_r{i}_"+names[i])
for i in names:
    key,=[k for k in j if k.startswith(f"R{i}_")]
    r=test(i)
    if i==18:
        for row,ref in zip(r["rows"],j[key]["rows"]):
            print("R18 reported vs local",ref,row)
            check(row["cos_32_to_16_linear"],ref["cos_32_to_16_linear"])
            if row["n_align"]>=32: check(row,ref)
    else:
        check(r,j[key])
        print(key,"checked (timing and residual AUROC separate)")
    if i==9: print("R9 residual reported and local",j[key]["auroc_residual_only"],r["auroc_residual_only"])
    if i==15: print("local R15",r)
    if i==16: print("R16",r)

# Mix each neighboring basis with the update domain.
for overlap in (0,.1,.5):
    s=src.replace("int_flat = ",f"""for h in (1,2):
        u=math.sqrt({overlap})*Q[:,:8]+math.sqrt(1-{overlap})*Q[:,h*8:(h+1)*8]
        P_dom[h]=u@u.T
    int_flat = """)
    print("R8 squared overlap",overlap,"interference",test(8,s)["cross_domain_interference_hierarchical"])

for expr in ["D","C","A","round(R,12)"]:
    s=src.replace("0.35 * R + 0.30 * D + 0.15 * C + 0.20 * A",expr)
    print("R9 single feature",expr,test(9,s)["auroc_combined_U"])

# Learn PCA basis on one draw, measure fresh observations from the same clusters.
s=src.replace("var_captured = ", """xs=[Q[:,i*3:i*3+3]@rng.normal(size=3)+0.08*rng.normal(size=d) for i in cs]
    xs=[x/np.linalg.norm(x) for x in xs]
    var_captured = """)
print("R12 fresh projection energy",test(12,s)["top12_variance_captured"])
print("R14",test(14)["rows"][2])
# Corrupt the importance prior by mixing in orthogonal nuisance directions.
for frac in (.25,.5,1):
    s=src.replace("P_rare = k_rare @ k_rare.T",f"prior=math.sqrt(1-{frac})*k_rare+math.sqrt({frac})*V[:,12:16]; P_rare=prior@prior.T")
    print("R14 nuisance energy",frac,test(14,s)["rows"][2])
# Compare the actual returned ID with the source and exact nearest neighbor.
s=src.replace("hits_r1 = hits_r3 = 0","hits_r1 = hits_r3 = 0; ids=[]").replace("_ = db.reshape","scores = db.reshape").replace("_ = db[top3[0]] @ q","""idx=top3[0]*n_per+np.argmax(db[top3[0]]@q)
        ids.append([idx==gi*n_per+qi%n_per,idx==np.argmax(scores),top3[0]==gi])""").replace('out = {\n        "N_total"', 'return np.mean(ids,axis=0)\n    out = {\n        "N_total"')
for noise in [.05,.1,.2]:
    print("R15 noise",noise,"source ID, exact agreement, region",test(15,s.replace("+ 0.05 * rng.normal(size=d)).astype",f"+ {noise} * rng.normal(size=d)).astype")))

for i in (16,18):
    rows=[test(i,src.replace(str(58000+i),str(seed))) for seed in range(65000,65030)]
    if i==16:
        print("R16 mean observational and randomized slopes",np.mean([[r["observational_beta_P_Y_given_X"],r["interventional_beta_P_Y_do_X"]] for r in rows],axis=0))
    else:
        for k in (2,3):
            print("R18",rows[0]["rows"][k]["n_align"],"median cosines",np.median([[v for name,v in r["rows"][k].items() if name.startswith("cos")] for r in rows],axis=0))
print("R20 direct",test(20,src.replace("x1 = _F(x0);","x1 = x0.copy();"))["summary"]["always_1step"]["acc"])
