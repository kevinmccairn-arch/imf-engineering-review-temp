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
    parent="61e9ba7861108f538177e88cb60ede904c9d5d58"
    rev="ced11a0a21fb65571ea9929a4f96c2c40f8653de"
    expected="6826f063ad878ab54ca51b38462d64a2b98b78c7ac7521aa677cff5809feb35c"
    n=112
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
        for filename in ["manifold_v1.py","manifold_v2.py","research_round112.py"]:
            (root/filename).write_bytes(get(filename))
        sys.path.insert(0,td)
        import research_round112 as r
        for k in j:
            if k.startswith("Q"):
                if k.startswith("Q2"):
                    # Use the execution parent, before the new report entered docs.
                    docs=root/"docs"
                    docs.mkdir()
                    files=git("ls-tree","-r","--name-only",j["commit"],"--","docs").decode().splitlines()
                    seen={}
                    for file in sorted(files):
                        if not Path(file).match("docs/research-round*.md"): continue
                        raw=git("show",j["commit"]+":"+file)
                        (root/file).write_bytes(raw)
                        for block in raw.decode(errors="ignore").split("\n\n"):
                            text=" ".join(block.strip().split())
                            if 90<=len(text)<=500:
                                seen.setdefault(text,file)
                    pairs=list(seen.items())[:256]
                    assert len(pairs)==j[k]["n_unique_docs"]
                    a,b=[set(f for t,f in group) for group in (pairs[:128],pairs[128:])]
                    print("Q2 fit and eval report counts, overlap",len(a),len(b),sorted(a&b))
                    for name in ("adapter_norm","original"):
                        row=j[k][name]
                        assert abs(row["mean_mse"]-2*(1-row["mean_cos"]))<1e-6
                    try:
                        import sentence_transformers
                    except ImportError as e:
                        print("Q2 corpus and metric checks only",e)
                        continue
                if k.startswith("Q5"):
                    getattr(r,"run_"+k.lower())()
                    continue
                got=getattr(r,"run_"+k.lower())()
                compare(got,j[k])
                print(k,"matched")
