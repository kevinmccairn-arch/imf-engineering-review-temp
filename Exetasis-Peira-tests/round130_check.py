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
    parent="89b22d89f33b55d303c53e3d4deb59d7b612289e"
    items=[("130","cc18b1a561c1c0041a2e056febbb93cf453f867e","c22ecdb01ac6a8a69888ce27177005b6570b82a681b8d05e8bf40010b27d185f"),
           ("130_part2","03fcb7fa62df9fd752a282e763736c514b98b94f","681b203505af720a4583d7cc9c15df2b66ffb5260807d227e05b3b5ca5ceb777"),
           ("130_part3","b458c9fb4d067508b8cb375a92bcc2e9a0f6f859","930980f0f7bd8eb789f5d49c3048955a1e0f7c10e1fa9614a45ddaeae2ee7325")]
    hashes=["97404bdfba94903f420e7f07b1e41b2ab2a50a60d9787fe1fb288ef54306723c","0ce99453f7606639a35116e09fe6aef25aee8e66ef11bfc9342248491685b9be","37fbfaf53093bb04f7ff3d12131327728fc5ff556159f1415707a29b5b29f7da"]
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
        for name in ['research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import importlib
        for n,_,_ in items:
            r=importlib.import_module('research_round'+n)
            for fn in list(vars(r)):
                if fn.startswith('run_'):
                    print(fn)
                    print(getattr(r,fn)())
