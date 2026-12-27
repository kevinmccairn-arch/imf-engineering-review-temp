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
    parent="833d58afe2c0668d3cbdb2ee0b2c597df166195c"
    items=[
        ("127","dddc3bf16782fa67b7934eae820434ca56239c81","e7bd0f10d4e959bad82926bb6b84cf9a0a73e2f7f1a1430d08e545b01a27bf4b"),
        ("127_part2","5319e72d035ddefd9420c9427c120c130282623a","eecfa7dd752ed68157b1c68c18f21f8d718d0e29d9fcf1eb70849b84ec32a3fe"),
        ("127_part3","bdb7f54dd75d0845cd0704fcae636bf941d68977","0e5a2dac96e1e4c008c3283082e5f599e4bdd8034bd08afe478da765fdcca3a1")]
    hashes=["fdcdc2c193283ff714c5886b84f24dac569c567f2da41f4af1d51415e5b28503","a2b8d69a00efae5ceab45d0d7a32691060a3121de8579433655b069c0bab6b51","df501b3e7d3fe845a91faccd4df0f452c2f91456939386d143aa12b1a3525683"]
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
            assert digest(script)==hashes.pop(0)
            parent=rev
            (root/name).write_bytes(script)
        (root/"research_round124.py").write_bytes(get("research_round124.py"))
        for name in ['research_round126','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import importlib
        for n,_,_ in [items[0],items[2],items[1]]:
            r=importlib.import_module('research_round'+n)
            for fn in sorted(vars(r),key=lambda f:f.startswith("run_4_durable")):
                if fn.startswith('run_'):
                    print(fn)
                    result=getattr(r,fn)()
                    if fn.startswith(('run_3','run_7','run_4_durable')): print(result)
