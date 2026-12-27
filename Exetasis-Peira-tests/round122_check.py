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
    parent="37c6e9e9ec273f559dc6b899b23301cb4e9396e4"
    items=[
        ("122","fcddedbdc9d5684e16b7d8ec702a6eb234b0bd02","505aa073bd2e55e3dab9fa5789343469abfd442ec30eb7330e73c8a3c539dc2f"),
        ("122_part2","b2ef00d0f706943c8c3a83ad85a384c12a125226","939a12263f99e4e0d308a359bbcf85782ac7c510ed42eabe514baf31bd331652")]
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
        for name in ['research_round119_math','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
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
                    if fn.startswith(('run_1','run_9','run_8')): print(result)
