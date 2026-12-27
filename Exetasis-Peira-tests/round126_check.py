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
    parent="ee4d1f001346907d52a3ae85b52fa2b8f1a2c8ab"
    items=[
        ("126","b6dbbaee12327719aac709f683e972f6cf419dc1","0cd0c86020c034120197e228dac8c0db90cf8499d66b846a66b4a0b85d87c375"),
        ("126_part2","833d58afe2c0668d3cbdb2ee0b2c597df166195c","d9697648f268c82bdee6c29d01eb2da0830f7d40397e8f117727fe269f3bf927")]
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
            if n=='126_part2': assert digest(script)=='9487450f75c532dc8c2ac7fc643d602d460d0b4efc4686d6d11cd8d148bc839f'
            parent=rev
            # Windows must release the SQLite handle before temporary directory cleanup.
            script=script.replace(b'            res = _worker_v124(*args, max_evals=1000)', b'            db.close()\n            res = _worker_v124(*args, max_evals=1000)')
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
                    try:
                        result=getattr(r,fn)()
                    except PermissionError as ex:
                        if not fn.startswith("run_7") or getattr(ex,"winerror",0)!=5: raise
                        print("FAIL Windows checkpoint replacement",ex.winerror,Path(ex.filename2).name)
                        continue
                    if fn.startswith(('run_1','run_5','run_7')): print(result)
