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

parent="c3922236c6a3c2849ec3d7ca7db06fbbfb8163d9"
for n,rev,expected in [
    (91,"19fd9bc575bc7e187b42091df75b47c10f0bac3b","b289e23e068c1ff627037347130b9c50d018c8a2ff9c0196159c2c8dae8f0a51"),
    (92,"1cdaf3c20de42785fb95e3a39a3c87d93b0a0daa","3e570ea1ffbb300c001f7b233831dfc544a95ff75daf2d5056bf58a7d5597433")]:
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
        assert unittest.TextTestRunner(stream=sys.stdout).run(unittest.defaultTestLoader.loadTestsFromModule(tests)).wasSuccessful()
    src=script.decode().split("def main(")[0].replace("import torch\n","")
    env=execute(src)
    for k in j:
        if not k.startswith("Q"):
            continue
        if k=="Q1_real_embedding_T":
            for row in j[k]["by_config"]:
                for kind in ["genuine","wrong"]:
                    count,total=map(int,row[kind+"_ok"].split("/"))
                    compare(list(env["_wilson_ci"](count,total)),row[kind+"_wilson95"])
            print(k,"Wilson intervals only, encoding not rerun")
            continue
        with contextlib.redirect_stdout(io.StringIO()):
            got=env["run_"+k[0].lower()+k[1:]]()
        compare(got,j[k])
        print(k,"matched")
    if n==91:
        print("R91 independent eval seeds 991400-991799")
        execute(src.replace("91400","991400"))["run_q3_input_dependent_T"]()

# Separate the two cleanup paths on the same events.
split=get("manifold_v2.py").decode()
assert split.count("elif clear_older_on_accept and cur_s <= vid:")==1
probe=src.replace('("no_write", 0.00, True),','').replace('("damped_a0.05", 0.05, True),','').replace('("damped_a0.15", 0.15, True),','')
for clear_reject in [True,False]:
    module=execute(split.replace("elif clear_older_on_accept and cur_s <= vid:",f"elif {clear_reject} and cur_s <= vid:"))
    scope=execute(probe)
    scope["VersionedProvisionalMemoryV2"]=module["VersionedProvisionalMemoryV2"]
    with contextlib.redirect_stdout(io.StringIO()):
        res=scope["run_q3_write_damping"]()
    for clear_accept,rec in zip([True,False],res.values()):
        print("clear accept",clear_accept,"clear reject",clear_reject,rec)

# Force two saves to interleave just before replacement on a private test path.
from unittest.mock import patch
from manifold_v1 import RollingIndexMigrator, _norm_rows
from manifold_v2 import ImmutableIndexStoreV2
rng=np.random.default_rng(93001)
X,Y=[_norm_rows(rng.normal(size=(80,16)).astype(np.float32)) for _ in range(2)]
mig=RollingIndexMigrator().fit(X,Y)
store=ImmutableIndexStoreV2(mig,Y,mig.project_docs(X),np.ones(80,bool))
with tempfile.TemporaryDirectory() as td:
    dest=Path(td)/"index.npz"
    original=os.replace
    def interleave(tmp,path):
        with patch.object(os,"replace",original):
            store.publish_batch(np.array([0]),Y[:1])
            assert store.save_checkpoint(dest)==1
        original(tmp,path)
    with patch.object(os,"replace",interleave):
        try:
            store.save_checkpoint(dest)
        except FileNotFoundError:
            print("Overlapping saves: first save lost its temp path, FileNotFoundError")
        else:
            raise AssertionError("Interleaving outcome changed")
    v,s=ImmutableIndexStoreV2.load_checkpoint(dest).snapshot_and_score(Y[:5])
    assert v==1
    np.testing.assert_allclose(s,store.snapshot_and_score(Y[:5])[1])
    print("Second save survived, version",v)
