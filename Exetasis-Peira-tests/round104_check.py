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

parent="e49bf8daa580133c1c8ee45ed3588de484acb0a9"
rev="0200fa7dae868411464e665bdfe2ddf0137a7cac"
expected="3e0911b66ab9ec4cba953ce60bc198bea4ef07008fda42b81039928427362ffb"
n=104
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
src=script.decode().split("def main(")[0]
env=execute(src)
for k in j:
    if not k.startswith(("Q","E")):
        continue
    with contextlib.redirect_stdout(io.StringIO()):
        got=env["run_"+k[0].lower()+k[1:]]()
    compare(got,j[k])
    print(k,"matched")
