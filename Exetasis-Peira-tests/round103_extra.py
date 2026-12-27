"""Run with NumPy and a Git checkout of Exetasis-Peira as the first argument."""
import contextlib, hashlib, io, json, os, subprocess, sys, tempfile, types, unittest
from pathlib import Path
import numpy as np

def compare(a,b):
    if isinstance(b,dict):
        assert a.keys()==b.keys()
        for k in b:
            compare(a[k],b[k])
    elif isinstance(b,list):
        assert len(a)==len(b)
        for x,y in zip(a,b):
            compare(x,y)
    elif isinstance(b,float):
        np.testing.assert_allclose(a,b,rtol=1e-5,atol=1e-6)
    else:
        assert a==b,(a,b)

def git(*args):
    return subprocess.check_output(["git","-C",sys.argv[1],*args])

def get(path):
    return git("show",rev+":"+path)

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def execute(s):
    sys.modules["review"]=types.ModuleType("review")
    env=vars(sys.modules["review"])
    env["__file__"]=__file__
    exec(s,env)
    return env

parent="791e6bd4b1cb73d420664c0b66e1630173d0248f"
rev="e49bf8daa580133c1c8ee45ed3588de484acb0a9"
expected="9f817ccff04b83a2ef125120c2225b3c18d7a1dc5e8a3b3a7d83a2c91994bcfe"
n=103
base=f"runs_v3/research_round{n}/"
raw=get(base+"results.json")
j=json.loads(raw)
script=get(f"research_round{n}.py")
assert git("rev-parse",rev+"^").decode().strip()==j["commit"]==parent
parent=rev
assert digest(raw)==expected==get(base+"MANIFEST.sha256").decode().split()[0]
assert digest(script)==j["script_sha256"]
print(n,"verified parent, manifest, script and result")
for name in ["manifold_v1","manifold_v2"]:
    mod=types.ModuleType(name)
    sys.modules[name]=mod
    exec(get(name+".py"),mod.__dict__)

from manifold_v2 import verify_write_with_coverage as gate
src=script.decode().split("def main(")[0]
def edit(code,a,b):
    assert code.count(a)==1,a
    return code.replace(a,b)

# Identity mapping. Only the final coordinate is unseen.
I=np.eye(16)
X=np.tile(I[:-1],(2,1))
for eps in (1.,.002,.0009,.0001):
    x=np.sqrt(1-eps**2)*I[0]+eps*I[-1]
    delta=-.3*eps*I[-1]
    print("missing fraction, decision, true gain",eps,gate(x,x,delta,X,X),-delta@delta)

# Scale X and Y together. Full rank identity with zero residual dof.
for scale in (1.,1e-12):
    print("scale, zero dof",scale,gate(I[0],np.zeros(16),.3*I[0],scale*I,scale*I))

# Gaussian one-sided boundary: m=0, delta=2e1, truth=e1, so gain=0.
# Fixed verification design repeated with independent noise realizations.
# Student quantiles for 95% one-sided: nu=1,4,16,48.
for nu,critical in [(1,6.313752),(4,2.131847),(16,1.745884),(48,1.677224)]:
    g=np.random.default_rng(104000+nu)
    Xv=g.normal(size=(16+nu,16))
    H=I[0]@np.linalg.pinv(Xv)
    P=Xv@np.linalg.pinv(Xv)
    errors=g.normal(size=(10000,len(Xv)))
    t=(errors@H)/(np.linalg.norm(H)*np.linalg.norm(errors-errors@P.T,axis=1)/np.sqrt(nu))
    for row,score in zip(errors[:20],t[:20]):
        Y=Xv.copy()
        Y[:,0]+=row
        actual=gate(I[0],np.zeros(16),2*I[0],Xv,Y)
        np.testing.assert_allclose(actual[2]/actual[3],score,atol=1e-10)
    print("nu, accepts /10000 default and matched",nu,int(sum(t>1.745884)),int(sum(t>critical)))

# Matched 20+20 split with scalar and directional margins, logging full
# publication/score path for the restarted and uninterrupted runs.
code=edit(src,'arms = ("cur40_uncond", "cur20_uncond", "cur20_ver20_dir")','arms = ("cur40_uncond", "cur20_uncond", "cur20_ver20_dir","dir_t4","scalar_t64")')
code=edit(code,'if arm == "cur20_ver20_dir":','if arm in ("cur20_ver20_dir","dir_t4","scalar_t64"):')
code=edit(code,'Xv, Yv, mode="directional")','Xv, Yv, mode="scalar" if arm=="scalar_t64" else "directional", t_margin={"cur20_ver20_dir":1.745884,"dir_t4":2.131847,"scalar_t64":1.669013}[arm])')
code=edit(code,"                if t == 12:","                if restart and t == 12:")
code=edit(code,"                _, scores = store.snapshot_and_score(q_all, calibrated=False)","""                ver, scores = store.snapshot_and_score(q_all, calibrated=False)
                log.append((arm,i,t,ver,tuple(upd_i),scores.tobytes()))""")
logs=[]
for restart in (True,False):
    env=execute(code)
    env.update(restart=restart,log=[])
    with contextlib.redirect_stdout(io.StringIO()):
        result=env["run_q3_fresh_equal_cost_index"]()
    logs.append(env["log"])
    for arm,row in result.items():
        if restart:
            print(arm,row)
        if arm in j["Q3_fresh_equal_cost_index"]:
            compare(row,j["Q3_fresh_equal_cost_index"][arm])
assert logs[0]==logs[1]
print("identical versions, updates, query scores across paired steps",len(logs[0]))

# Fixed half-strength predictor (not a blend of two learned predictors).
fixed=edit(src,'for mode in ("global", "pooled_50", "count_weighted", "local", "adaptive_pred_time"):', 'for mode in ("global","fixed_half"):')
fixed=edit(fixed,'if mode == "global": w = wg','if mode == "fixed_half": w = 0.5\n                elif mode == "global": w = wg')
execute(fixed)["run_q4_reliability_reversal_delay"]()
