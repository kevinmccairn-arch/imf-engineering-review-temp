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

parent="38ee3c30dad2eb1eed900d397cb979e1feb79f64"
rev="53417547873653e5e2ef50bb3594f4ceefc73af7"
expected="dcca956da5f325d9593df255eafacb2e58476e0d8dbadcd5f85be7f9b9165e1a"
n=99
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

from manifold_v1 import _norm_rows,RollingIndexMigrator
from manifold_v2 import ImmutableIndexStoreV2 as Store
src=script.decode().split("def main(")[0]
env=execute(src)
g=np.random.default_rng(100001)
x,y=[_norm_rows(g.normal(size=(80,16)).astype(np.float32)) for _ in range(2)]
mig=RollingIndexMigrator().fit(x,y)
def fresh():
    return Store(mig,y,mig.project_docs(x),np.ones(80,bool))
with tempfile.TemporaryDirectory() as td:
    dest=Path(td)/"index.npz"
    a,b=fresh(),fresh()
    a.publish_batch(np.array([0]),-y[:1])
    a.save_checkpoint(dest)
    for k in (1,2):
        b.publish_batch(np.array([k]),-y[k:k+1])
    b.save_checkpoint(dest)
    restored=Store.load_checkpoint(dest)
    print("independently initialized v2, version and A edit retained",restored._version,np.array_equal(restored._Y[0],-y[0]))

# Keep all proposals and random draws fixed. Only vary the injected
# residual strength on false proposals, leaving the gate threshold fixed.
for shift in (.12,.08,.04):
    code=src.replace("0.12 * np.outer(Xw",str(shift)+" * np.outer(Xw")
    code=code.replace('arms = ("feedback_only", "forced_reject", "gate_disabled", "gate_enabled", "rate_matched_random")','arms = ("gate_enabled",)')
    print("injected strength",shift)
    execute(code)["run_q2_measured_gate"]()

# Vary feedback delay and individual fact frequency separately.
def hedge(nrare,delay):
    code=src.replace("g.integers(90, 100)", "g.integers(100-nrare, 100)").replace("g.integers(0, 90)", "g.integers(0, 100-nrare)")
    code=code.replace("            for t in range(n_steps):","            pending={}\n            for t in range(n_steps):")
    code=code.replace("                if g.random() < 0.25:\n                    glob.resolve_versioned", """                if g.random() < 0.25:
                    pending[t+delay]=(fid,truth,t)
                if t in pending:
                    fid,truth,t=pending.pop(t)
                    glob.resolve_versioned""")
    e=execute(code)
    e.update(nrare=nrare,delay=delay)
    with contextlib.redirect_stdout(io.StringIO()):
        return e["run_q4_feedback_gap_and_100facts"]()["hedge_100facts_25pct_audit"]
for nr,delay in [(10,0),(50,0),(50,100)]:
    h=hedge(nr,delay)
    if (nr,delay)==(10,0):
        compare(h,j["Q4_feedback_gap_and_100facts"]["hedge_100facts_25pct_audit"])
    print("rare IDs, delay, hot/rare MSE",nr,delay,{k:np.round(list(v.values()),4).tolist() for k,v in h.items()})

# Group residuals by repeated input. Sum within group and normalize by
# group energy, eliminating all within-pair terms from the numerator.
def trial(i,rho):
    X,N,u,b,v=env["_gen_512_episode"](np.random.default_rng(i),64,128,rho)
    angles=np.deg2rad(np.arange(0,91,15))
    dirs=np.outer(u,np.cos(angles))+np.outer(b,np.sin(angles))
    z=X@v
    C=X.T@N
    a=X.T@z
    def coefs(m,w):
        return (np.sum(m*m),2*(w@m)@dirs,w@w)
    def group(r):
        return np.concatenate((r[:128]+r[128:256],r[256:]))
    def curve(m,w):
        c,l,q=coefs(m,w)
        return np.r_[c,c+.15*l+.15**2*q,c+.20*l+.20**2*q]
    num=curve(C,a)
    return np.array([num/curve(N,z)-1,num/curve(group(N),group(z))-1])
thr=np.quantile([trial(i,0)[:,0] for i in range(12000000,12001000)],.975,axis=0)
print("rho=0 frozen thresholds",thr)
for rho in (0,.25,.5):
    scores=np.array([trial(i,rho) for i in range(13000000,13001000)])
    for k in range(2):
        ok=scores[:,k,:]<thr[k]
        print("rho, statistic, accepted/1000 (genuine, worst .15, worst .20)",rho,["pooled","grouped"][k],ok[:,0].sum(),ok[:,1:8].sum(0).max(),ok[:,8:].sum(0).max())
