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

parent="1cdaf3c20de42785fb95e3a39a3c87d93b0a0daa"
rev="890fad41f5c454c74de702a169a20fdb4be116b2"
expected="81ac2e2447599b61a703cd4c8269b49815413655377b05232f58391a68c112d3"
n=93
base=f"runs_v3/research_round{n}/"
raw=get(base+"results.json")
j=json.loads(raw)
script=get(f"research_round{n}.py")
assert git("rev-parse",rev+"^").decode().strip()==j["commit"]==parent
parent=rev
assert digest(raw)==expected==get(base+"MANIFEST.sha256").decode().split()[0]
assert digest(script)==j["script_sha256"]
assert digest(get("manifold_v2.py"))==j["module_v2_sha256"]
print(n,"verified parent, manifest, script, module and result")
for name in ["manifold_v1","manifold_v2"]:
    mod=types.ModuleType(name)
    sys.modules[name]=mod
    exec(get(name+".py"),mod.__dict__)
    tests=types.ModuleType("test_"+name)
    exec(get(tests.__name__+".py"),tests.__dict__)
    passed=unittest.TextTestRunner(stream=sys.stdout).run(unittest.defaultTestLoader.loadTestsFromModule(tests)).wasSuccessful()
    print(name,"suite passed",passed)
src=script.decode().split("def main(")[0].replace("import torch\n","")
env=execute(src)
for k in j:
    if not k.startswith("Q"):
        continue
    if k=="Q1_disjoint_real_T":
        for row in sum(j[k].values(),[]):
            for kind in ["genuine","wrong"]:
                count,total=map(int,row[kind+"_ok"].split("/"))
                compare(list(env["_wilson_ci"](count,total)),row[kind+"_wilson95"])
        print(k,"Wilson intervals only, encoding not rerun")
        continue
    with contextlib.redirect_stdout(io.StringIO()):
        got=env["run_"+k[0].lower()+k[1:]]()
    if k.startswith("Q4"):
        print("first Q4",got,"matches",got==j[k])
        import threading
        from unittest.mock import patch
        cls=env["ImmutableIndexStoreV2"]
        original_save=cls.save_checkpoint
        lock=threading.Lock()
        def serial(*args):
            with lock:
                return original_save(*args)
        diag=execute(src.replace("errs.append(repr(e))","errs.append(repr(e)); failures.append(repr(e))"))
        for method in (original_save,serial):
            diag["failures"]=[]
            with patch.object(cls,"save_checkpoint",method),contextlib.redirect_stdout(io.StringIO()):
                trials=[diag["run_q4_concurrent_checkpoints"]() for _ in range(5)]
            print(method.__name__,"errors per 160", [t["errors"] for t in trials],"reloads",sum(t["exact_reload"] for t in trials),"types",sorted(set(diag["failures"])))
        continue
    compare(got,j[k])
    print(k,"matched")

# Reproduce document draws up to the embedding lookup.
for ds,base_seed in [("SciFact",93000),("NFCorpus",95000)]:
    counts=[]
    for seed in range(base_seed+1100,base_seed+1500):
        g=np.random.default_rng(seed)
        q=g.normal(size=64)
        q/=np.linalg.norm(q)
        for _ in range(2):
            env["_sample_rot_noise"](g,256,64,.15,q)
        counts.append(len(set(g.integers(0,1000,size=512))))
    print(ds,"distinct rows per 512 draws, min mean max",min(counts),np.mean(counts),max(counts))

# Reuse the exact overnight learner generator with the R93 implementation.
from manifold_v2 import InterruptibleRangefinderV2 as Learner, VersionedProvisionalMemoryV2 as Memory
night=Path(__file__).with_name("overnight.py").read_text(encoding="utf-8")
exec(night[night.index("def rng("):night.index("def recall(")])
exec(night[night.index("def learner("):night.index("def ledger(")])
runs=[learner(i) for i in range(1000,1100)]
for scale in ("0.5","1.0","2.0"):
    cells=[r[scale] for r in runs]
    assert all(c["finite"] for c in cells)
    print("scale, median peak, median late",scale,np.median([c["peak"] for c in cells]),np.median([c["late"] for c in cells]))

for feedback in (False,True):
    s=Memory(np.zeros((4,8)))
    v=np.ones(8)
    for t in range(100000):
        if feedback:
            s.stage(t%4,t,v)
            _,c=s.read(t%4)
        else:
            c=None
        s.resolve_versioned(t%4,t,False,v,c,v if feedback else None)
    blob=json.dumps(s.save_state(),separators=(",",":"))
    restored=Memory.load_state(json.loads(blob))
    print("feedback, serialized bytes, feedback IDs",feedback,len(blob.encode()),len(restored.seen_feedback_ids))

from unittest.mock import patch
from manifold_v1 import RollingIndexMigrator, _norm_rows
from manifold_v2 import ImmutableIndexStoreV2
g=np.random.default_rng(93001)
X,Y=[_norm_rows(g.normal(size=(80,16)).astype(np.float32)) for _ in range(2)]
mig=RollingIndexMigrator().fit(X,Y)
store=ImmutableIndexStoreV2(mig,Y,mig.project_docs(X),np.ones(80,bool))
with tempfile.TemporaryDirectory() as td:
    dest=Path(td)/"index.npz"
    original=os.replace
    def interleave(tmp,path):
        with patch.object(os,"replace",original):
            store.publish_batch(np.array([0]),-Y[:1])
            assert store.save_checkpoint(dest)==1
            assert store.load_checkpoint(dest).snapshot_and_score(Y[:5])[0]==1
        original(tmp,path)
    with patch.object(os,"replace",interleave):
        assert store.save_checkpoint(dest)==0
    disk,scores=store.load_checkpoint(dest).snapshot_and_score(Y[:5])
    live,reference=store.snapshot_and_score(Y[:5])
    print("after verified v1 and delayed v0 save, live, disk, max score difference",live,disk,np.max(abs(scores-reference)))
    assert disk==0 and live==1 and not np.allclose(scores,reference)
