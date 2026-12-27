"""Run with NumPy and a Git checkout of Exetasis-Peira as the first argument."""
import contextlib, hashlib, io, json, os, subprocess, sys, tempfile, types, unittest
from pathlib import Path
import numpy as np

def git(*args):
    return subprocess.check_output(["git","-C",sys.argv[1],*args])

def get(path):
    return git("show",rev+":"+path)

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

if __name__ == "__main__":
    parent="ea61ee2514e33a174e3684a66d6ec399d4ca8cc1"
    items=[
        ("121","642b74a4b93648a9fc69262c420a96f8d4754d18","eca3830244974d2deeab1cb0c596f4d92110da7bc4bc40cd63d99ee667a68e7a"),
        ("121_part2","37c6e9e9ec273f559dc6b899b23301cb4e9396e4","3b6b521cb8e8269d6b13e9568826cfe2fbd7c21087bd16a07a7aa2c5792c8bfa")]
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        for n,rev,expected in items:
            base=f"runs_v3/research_round{n}/"
            raw=get(base+"results.json")
            j=json.loads(raw)
            name=f"research_round{n}.py"
            script=get(name)
            assert git("rev-parse",rev+"^").decode().strip()==j["commit"]==parent
            assert digest(raw)==expected==get(base+"MANIFEST.sha256").decode().split()[0]
            assert digest(script)==j["script_sha256"]
            print(n,"verified parent, manifest, script and result")
            parent=rev
            (root/name).write_bytes(script)
        for name in ['manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import importlib
        for n,_,_ in items:
            r=importlib.import_module('research_round'+n)
            for fn in vars(r):
                if fn.startswith('run_'):
                    print(fn)
                    result=getattr(r,fn)()
                    if fn.startswith(('run_1','run_3','run_7')): print(result)
