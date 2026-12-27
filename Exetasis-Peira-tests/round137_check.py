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
    parent="c7c521d70bfb246c370450c914f295b4396238db"
    items=[("137","1cc2a2674fcc3a870071f7bb4db655ca3118e7f2","fcc64a2d50f4e7ee04ecf159a6aca62442bb55aff2477e3a3f6c28151dedf7d1"),
           ("137_part2","1276e749a9ac3407ef4504f713f8f54088d0b29f","98e3dba146485606e338ddb9fc9cc28a63e110721dc843d67499925a887f9458")]
    hashes=["8d54900bc5d8ca7f0c084945637eab7435eb568223b5caeba78ebc480529a3b0","0c3bfdd7942c9098a64738d6f562832e5feeb525388002b1a2fdf3cecba3ed26"]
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
            assert digest(get('round137_worker.py'))=='e1115e56ca09668788c46a8d8ec03916dd3cac166212966d05abbefc94b2e0da'
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['research_round126','round137_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import research_round137 as r
        np.seterr(over='ignore')
        print(r.run_1_migrate_prior_quarantine())
        print(r.run_2_exact_fp64_restore())
        print(r.run_3_large_boundary_replay())
