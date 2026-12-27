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

if __name__ == "__main__":
    parent="6eddd54a07dfac42fcfad8823029a8d614b2ec50"
    rev="1aa73c39b7ad7f467ccc49e2448dd4f936825585"
    expected="fadbbc9cf41821f76d3d0d6e4629bf581a3c068f6eef5b9ffcb94a2f72e9b4ee"
    n=117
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
        tests=types.ModuleType("test_"+name)
        exec(get(tests.__name__+".py"),tests.__dict__)
        passed=unittest.TextTestRunner(stream=sys.stdout).run(unittest.defaultTestLoader.loadTestsFromModule(tests)).wasSuccessful()
        assert passed
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        for filename in ["manifold_v1.py","manifold_v2.py","research_round117.py"]:
            (root/filename).write_bytes(get(filename))
        sys.path.insert(0,td)
        import research_round117 as r
        for k in j:
            if k.startswith("Q"):
                if k.startswith("Q4"):
                    print("Q4 separate ONNX replay in round117_embeddings.py")
                    continue
                got=getattr(r,"run_"+k.lower())()
                def no_time(obj):
                    if isinstance(obj,dict):
                        return {a:no_time(b) for a,b in obj.items() if not a.endswith("_ms")}
                    return obj
                compare(no_time(got),no_time(j[k]))
                print(k,"matched excluding timing")
