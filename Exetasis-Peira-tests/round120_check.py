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
    parent="2a77236314833c9928b90b16ff48351d6d571d94"
    items=[
        ("119","9e586af75a643badf3cc471a5a52b48c4b5061d9","256e24350a52455f78ac005fee91129d78daa8932a36d6e7f69af4b05b9be008"),
        ("119_math","717032fd8dee2543f383c4aaac7c79a49ceca53a","46307da005d4f15d138ad8fb8c9496f83e03669e6b51783b697cb753e5fc9482"),
        ("119_final","dade15c07d43772dcb5ea837a4f14c527f496211","36d648ad381ddf07e1305cacad1c7a863f0474ac310ceac34a40eb2c7b21ee4a"),
        ("120","ea61ee2514e33a174e3684a66d6ec399d4ca8cc1","5b6fb4c9c6a8d3dfbcc643374bf84725fad61c4439f363d3f3fb1dd8401dfd28")]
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
            if n=='120':
                # Collect ALL child exits before cleanup, even if a worker failed.
                for tag in ['d','h']:
                    start=script.index(f'        res_{tag} = ['.encode())
                    end=script.index(f'        wall_{tag} ='.encode(),start)
                    script=script[:start]+f"""        outputs=[p.communicate(timeout=90) for p in procs]
        errors=[err.strip().splitlines()[-1] for p,(_,err) in zip(procs,outputs) if p.returncode]
        print('32 workers {tag} failures',len(errors),sorted(set(errors)))
        res_{tag}=[json.loads(o) for o,e in outputs if o.strip()]
""".encode()+script[end:]
                script=script.replace(b'stdout=subprocess.PIPE, text=True',b'stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True')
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
                    if fn.startswith(('run_18','run_7','run_1_32')): print(result)
