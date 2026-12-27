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
    parent="bdb7f54dd75d0845cd0704fcae636bf941d68977"
    items=[
        ("128","3716a758456be3a363aa2959fed57350ea29b1f1","4e35c946a8e334fbdf0159a17b211842f5698fd946be8c626fa11c0aabbfaf55"),
        ("128_part2","3b73c5cff214ce6bd056b1df0f6f38495faeb4fb","1543d09487d149dc4f2259e979916dcfa59a6b4b02d3ccc4be057033e51353f4"),
        ("128_part3","fcf20bcf9fea4f563c80347d6d06414032eb6cf8","7622560073f31826fecf57b5d48e954586673e1987c33f053b71000a2c2c5463")]
    hashes=["69f0c8b101f665c4932f945f099d14ab15bb8bbd7125842a229d874e59b4d9e6","f580fd6ba37f2d3543290758f284fefdc7bc1d7499df044ca942e860ceaff508","b43ed353fb75ff1faaf8cd83f850766d2ddfbe674bee6c0c1bfccc1638cad703"]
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
            # Drop last file mapping before Windows temporary-directory cleanup.
            (root/name).write_bytes(script.replace(b'        mms.clear()',b'        del mm\n        mms.clear()'))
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
                    if fn.startswith(('run_2','run_3','run_4')): print(result)
