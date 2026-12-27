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

parent="802bc7b27dc10a8cf34e302b8adc690b72ea2be2"
rev="38ee3c30dad2eb1eed900d397cb979e1feb79f64"
expected="bcafebac27b73987dd3c067e54c527de4e5f9c20de36dea928340edc6f8eb51a"
n=98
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
env=execute(script.decode().split("def main(")[0])
from manifold_v1 import _norm_rows, RollingIndexMigrator
from manifold_v2 import input_dependent_T as T, ImmutableIndexStoreV2 as Store, VersionedProvisionalMemoryV2 as Memory

# Two stores start at v0. A saves one edit, B saves two independent edits.
g=np.random.default_rng(98101)
x,y=[_norm_rows(g.normal(size=(80,16)).astype(np.float32)) for _ in range(2)]
mig=RollingIndexMigrator().fit(x,y)
with tempfile.TemporaryDirectory() as td:
    dest=Path(td)/"shared.npz"
    Store(mig,y,mig.project_docs(x),np.ones(80,bool)).save_checkpoint(dest)
    a,b=[Store.load_checkpoint(dest) for _ in range(2)]
    a.publish_batch(np.array([0]),-y[:1])
    b.publish_batch(np.array([1]),-y[1:2])
    a.save_checkpoint(dest)
    try:
        b.save_checkpoint(dest)
    except ValueError:
        print("equal version conflict detected")
    else:
        raise AssertionError("expected conflict")
    b.publish_batch(np.array([2]),-y[2:3])
    b.save_checkpoint(dest)
    restored=Store.load_checkpoint(dest)
    print("after stale branch advances to v2, version and row 0 edit retained",restored._version,np.array_equal(restored._Y[0],-y[0]))

# A gap can advance the expiry watermark across a recently seen ID.
m=Memory(np.zeros((1,2)),max_feedback_lateness=4)
for vid in [1,2,3,4,5,5]:
    ok=m.resolve_versioned(0,vid,False,np.ones(2),np.ones((4,2)),np.ones(2),commit_write=False)
    print("id applied duplicate expired",vid,ok,m.duplicate_feedback,m.expired_late_feedback)

# Same events and RNG calls as Q2, change only probability of admission.
src=script.decode().split("def main(")[0]
for label,rule in [("original","0.85 if is_genuine else 0.15"),("unselective","597/2400"),("higher FPR","0.85 if is_genuine else 0.30")]:
    code=src.replace("0.85 if is_genuine else 0.15",rule).replace('arms = ("feedback_only", "forced_reject", "gate_disabled", "gate_enabled")','arms = ("gate_enabled",)')
    print(label,flush=True)
    execute(code)["run_q2_unified_write_retrieval"]()

# Each 512-row episode estimates the noise axis from pair differences.
# Compare a held-out two-axis statistic with a pooled input-residual score.
# Calibrate the complete procedure using a separate set of null episodes.
def episode(seed,deg,strength,pairs):
    g=np.random.default_rng(seed)
    d=64
    u,b,v=np.linalg.qr(g.normal(size=(d,3)))[0].T
    direction=np.cos(np.deg2rad(deg))*u+np.sin(np.deg2rad(deg))*b
    x=_norm_rows(g.normal(size=(512-pairs,d)))
    def noise(n):
        return .15*(np.sqrt(.9/d)*g.normal(size=(n,d))+np.sqrt(.1)*np.outer(g.normal(size=n),u))
    sig=strength*np.outer(x@v,direction)
    r1,r2=noise(pairs)+sig[:pairs],noise(pairs)+sig[:pairs]
    r=noise(512-2*pairs)+sig[pairs:]
    diff=r1-r2
    first=np.linalg.eigh(diff.T@diff)[1][:,-1]
    second=env["_estimate_u2"](r1,r2,first)
    score=max(T(r,x[pairs:],axis) for axis in (first,second))
    cross=x[:pairs].T@(r1+r2)+x[pairs:].T@r
    energy=np.sum(r1*r1)+np.sum(r2*r2)+np.sum(r*r)
    return score,np.sum(cross*cross)/energy-1
for pairs in (32,128):
    cal=np.array([episode(i,0,0,pairs) for i in range(990000,990800)])
    thr=np.quantile(cal,.975,axis=0)
    for deg in (-1,0,30,60,90):
        values=np.array([episode(i,deg,0 if deg==-1 else .15,pairs) for i in range(991000,991400)])
        print("pairs angle (-1 genuine) accepted /400 (axes, pooled)",pairs,deg,(values<thr).sum(0),flush=True)

# New validation seeds. Freeze pilot cutoff for 128 pairs, also test 512 unique
# inputs with a separately fitted null. No axes needed for the pooled score.
def pooled(seed,pairs):
    g=np.random.default_rng(seed)
    d=64
    u,b,v=np.linalg.qr(g.normal(size=(d,3)))[0].T
    x=_norm_rows(g.normal(size=(512-pairs,d)))
    x=np.vstack([x,x[:pairs]])
    r=.15*(np.sqrt(.9/d)*g.normal(size=(512,d))+np.sqrt(.1)*np.outer(g.normal(size=512),u))
    z=.15*(x@v)
    c=x.T@r
    a=x.T@z
    theta=np.deg2rad([0,30,60,90])
    dirs=np.outer(u,np.cos(theta))+np.outer(b,np.sin(theta))
    num,den=np.sum(c*c),np.sum(r*r)
    vals=(num+2*(a@c)@dirs+a@a)/(den+2*(z@r)@dirs+z@z)-1
    return np.r_[num/den-1,vals]
for pairs in (128,0):
    cutoff=thr[1] if pairs else np.quantile([pooled(i,0)[0] for i in range(992000,992800)],.975)
    trials=np.array([pooled(i,pairs) for i in range(993000,995000)])
    print("validation pairs, cutoff, accepted /2000 (genuine, 0,30,60,90)",pairs,cutoff,(trials<cutoff).sum(0))
