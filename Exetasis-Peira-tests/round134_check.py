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
    parent="4e6076cff883fcd8b4bd1190ad9dfd65d32dd06e"
    items=[("134","a906bd1c3d0bf8d5615cf1fa702a1ce11ee1ee76","8ee5a33b769bd51328fa18b75da66a678345ebdff3e4b34f10587b05a4b382d6"),
           ("134_part2","2eb4dc5dc0e4c357e106037cc468ccc687833dfd","9ccf2e4d7694dac3ded0d599eddd68e38aa0f398548c701e0071b2242ce066af")]
    hashes=["5ac9547e2be9e6d3db6d89a69a51400e221ac681503f992f0625137c01cb6e24","d773f2412020bef2dbe6cb5c4c58f83a4fc7c0799c0901542ef4ab63eeca07e2"]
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
            assert digest(get('round134_worker.py'))=='06fe86c9a206b3a252f59bf590acd40834d888a3586442f910e4aa5717bfcae5'
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['research_round126','round134_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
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
