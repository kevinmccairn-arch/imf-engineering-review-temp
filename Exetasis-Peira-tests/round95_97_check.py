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

parent="ae5d7c089cf6c55e23837e320e1d549891f59a62"
for n, rev, expected in [
 (95,"629f1d2d18d478d0d4a931aa3b46b0916ce224e4","2e84fdb2b50d6136e476af6925d1cba69641ddd030cfdf2071a9f4b89c17e4d2"),
 (96,"e03cd578809758d4c94969816e9e0c6de6a839e4","47ce56ccc1227fa9124d56d3d244e1a300299d882cb8b450aedc488b67b2e155"),
 (97,"802bc7b27dc10a8cf34e302b8adc690b72ea2be2","0268549e96aa704a0bd4986ecf4fa9555d9d79f7410654c7c2609f435699eadd")]:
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
        if n==97: assert passed
    src=script.decode().split("def main(")[0]
    env=execute(src)
    for k in j:
        if not k.startswith(("Q","E")):
            continue
        with contextlib.redirect_stdout(io.StringIO()):
            got=env["run_"+k[0].lower()+k[1:]]()
        if k=="Q1_checkpoint_monotonic":
            print("local concurrent reads",got["concurrent_reads_ok"],"errors",got["concurrent_errors"])
            assert got.pop("concurrent_reads_ok")>0
            j[k].pop("concurrent_reads_ok")
        try:
            compare(got,j[k])
            print(k,"matched")
        except AssertionError as err:
            print(k,"mismatch",str(err)[:250])
