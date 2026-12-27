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
    parent="2eb4dc5dc0e4c357e106037cc468ccc687833dfd"
    items=[("135","10d2456fe3852e43d6433974f65279050383d493","d6aaa4c64adca8a831aab8e72f94d08a0309639e14632f99179e8c3361c02cac"),
           ("135_part2","789ae9f2a36e925d37682708ce87d0d5b9b3cb8c","87ad07eb52cffa9d0f0479e56e3c156216b0ca4edda0eef5794d0072a73b4a6b")]
    hashes=["a60d3c52a655767d8caf8966ec5101bb44e78eebfb8a909b6101a8bf0fc4adcd","abd8bfaeb667b9beb1912311f022cbdb04c54e6ae3d077d27b243288bb685c6b"]
    print(sys.platform,sys.version,np.__version__,os.getenv('OPENBLAS_NUM_THREADS'))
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
            assert digest(get('round135_worker.py'))=='dd6146d6921c846ce415f367b29803bc629b2d05c2e0c70f4d645950131fe963'
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['research_round126','round135_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import importlib
        for n,_,_ in items:
            r=importlib.import_module('research_round'+n)
            for fn in list(vars(r)):
                if fn.startswith('run_') and not fn.startswith('run_6_'):
                    print(fn)
                    print(getattr(r,fn)())
