"""Run with NumPy and the path to a Git checkout containing Round 97."""
import sys, types, subprocess, tempfile, json
from pathlib import Path
import numpy as np

rev="802bc7b27dc10a8cf34e302b8adc690b72ea2be2"
for name in ["manifold_v1","manifold_v2"]:
    mod=types.ModuleType(name)
    sys.modules[name]=mod
    exec(subprocess.check_output(["git","-C",sys.argv[1],"show",rev+":"+name+".py"]),mod.__dict__)
from manifold_v1 import _norm_rows,RollingIndexMigrator
from manifold_v2 import VersionedProvisionalMemoryV2 as Memory,ImmutableIndexStoreV2 as Store,input_dependent_T as T

# Closely match R93, using global time IDs as well as per-fact IDs.
v=np.ones(8)
for scheme in ("per_fact","global"):
    s=Memory(np.zeros((4,8)))
    for t in range(100000):
        vid=t//4 if scheme=="per_fact" else t
        s.stage(t%4,vid,v)
        _,c=s.read(t%4)
        s.resolve_versioned(t%4,vid,False,v,c,v)
        if t+1 in (10000,100000):
            blob=json.dumps(s.save_state(),separators=(",",":"))
            s=Memory.load_state(json.loads(blob))
            print(scheme,t+1,"bytes",len(blob.encode()),"pending IDs",len(s.seen_feedback_ids),"updates",s.updates)
s=Memory(np.zeros((1,8)))
for vid in (0,0,1026,2):
    ok=s.resolve_versioned(0,vid,False,v,c,v,commit_write=False)
    print("version",vid,"applied",ok,"expired counter",s.expired_late_feedback)

# Equal version, divergent contents from two instances using a shared baseline.
g=np.random.default_rng(98101)
x,y=[_norm_rows(g.normal(size=(80,16)).astype(np.float32)) for _ in range(2)]
mig=RollingIndexMigrator().fit(x,y)
with tempfile.TemporaryDirectory() as td:
    dest=Path(td)/"shared.npz"
    old=Store(mig,y,mig.project_docs(x),np.ones(80,bool))
    old.save_checkpoint(dest)
    a,b=[Store.load_checkpoint(dest) for _ in range(2)]
    a.publish_batch(np.array([0]),-y[:1])
    b.publish_batch(np.array([1]),-y[1:2])
    assert a.save_checkpoint(dest)==1
    va,sa=Store.load_checkpoint(dest).snapshot_and_score(y[:5])
    assert old.save_checkpoint(dest)==1
    np.testing.assert_allclose(Store.load_checkpoint(dest).snapshot_and_score(y[:5])[1],sa)
    assert b.save_checkpoint(dest)==1
    vb,sb=Store.load_checkpoint(dest).snapshot_and_score(y[:5])
    print("stale v0 blocked, divergent versions",va,vb,"max score change",float(abs(sa-sb).max()))

# Known primary axis. Contrast the exact change axis with an unrelated second
# axis from the orthogonal complement, paired on identical input and noise.
def scores(seed,change):
    g=np.random.default_rng(seed)
    x=_norm_rows(g.normal(size=(128,64)))
    u,b,z,v=np.linalg.qr(g.normal(size=(64,4)))[0].T
    r=.15*(np.sqrt(.9/64)*g.normal(size=x.shape)+np.sqrt(.1)*np.outer(g.normal(size=128),u))
    r+=change*np.outer(x@v,b)
    return [T(r,x,axis) for axis in (u,b,z)]
thr=np.quantile([max(scores(i,0)[:2]) for i in range(980000,980600)],.975)
for change in (0,.30):
    vals=np.array([scores(i,change) for i in range(981000,982000)])
    print("change",change,"threshold",thr,"accepted of 1000, exact vs unrelated second axis",
          *[int((vals[:,[0,k]].max(1)<thr).sum()) for k in (1,2)])
for n in (77,128,192,256,320,384):
    windows=4*(n//32)
    print("cal rows/window, windows, recall rows, total",n,windows,512-n,n*windows+512-n)
