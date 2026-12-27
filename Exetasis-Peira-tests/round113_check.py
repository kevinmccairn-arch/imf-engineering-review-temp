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
    parent="ced11a0a21fb65571ea9929a4f96c2c40f8653de"
    rev="fd3643ad2b1b3e4dd55fa5677df8f624fba7568f"
    expected="ff5d4b9b32227a8ba497ba8223f79b9216fdcd20163d2971f73241caaf94094c"
    n=113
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
        for filename in ["manifold_v1.py","manifold_v2.py","research_round113.py"]:
            (root/filename).write_bytes(get(filename))
        sys.path.insert(0,td)
        import research_round113 as r
        for k in j:
            if k.startswith("Q"):
                if k.startswith("Q3"):
                    print("Q3 separate ONNX replay in round113_embeddings.py")
                    continue
                got=getattr(r,"run_"+k.lower())()
                if k.startswith("Q5"):
                    assert all(got[key]["ok"]==j[k][key]["ok"] for key in got)
                    print("Q5 decisions matched. Local timings above.")
                else:
                    compare(got,j[k])
                    print(k,"matched")
