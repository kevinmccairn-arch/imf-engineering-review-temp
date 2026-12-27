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
    parent="5730328937f4b4fdc17eea27038b1ec62993ad0c"
    items=[
        ("125","57e65295ac59e0b2041498fc780243ca741df73e","1b886d1a8ce750796601e19a9edd4d55791fc85e1a903fc0563396466cd44f10"),
        ("125_part2","ee4d1f001346907d52a3ae85b52fa2b8f1a2c8ab","34e8375046e2adfac80d7ccf7f5d5c764591005949d2d121e6e77e31cf7c8ff9")]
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
        (root/"research_round124.py").write_bytes(get("research_round124.py"))
        for name in ['manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import importlib
        for n,_,_ in items:
            r=importlib.import_module('research_round'+n)
            for fn in list(vars(r)):
                if fn.startswith('run_'):
                    print(fn)
                    result=getattr(r,fn)()
                    if fn.startswith(('run_1','run_5','run_7')): print(result)
