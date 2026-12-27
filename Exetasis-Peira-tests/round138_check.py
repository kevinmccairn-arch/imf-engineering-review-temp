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
    parent="1276e749a9ac3407ef4504f713f8f54088d0b29f"
    items=[("138","b8b66501d5ede5d8525203d8618b335052043aff","9da1ebdc056a25c04a467ef8cbcfd67c5eb4550cb4bc5a08e9d13b8ada3a8a63"),
           ("138_part2","df656c97b327c7ae01a24d14eb7c313659f70c23","12b5dd2cf436ddf3bd41c31ade493b567226a1cd8f01aec6b9b0530e504606dc")]
    hashes=["bb1acef7ba6fd82f24d058235528a868004b1f1f60f8a21f2400f7db8f06a86d","a075c3effd420a99049d8d59dfd0f41bdef7c2b5bc853c4460c3771b78cab5e5"]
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
            assert digest(get('round138_worker.py'))=='acc2c0d775eba722ac438c5a9ace495953530db91e40de2cc81ef72b3830de5b'
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round134_worker','round135_worker','round136_worker','research_round126','round138_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import research_round138 as r
        np.seterr(over='ignore')
        for fn in (r.run_1_successor_chain_integrity,r.run_2_audit_previously_repaired,r.run_5_fp_exclusion_safety,r.run_4_exact_score_cutoffs):
            print(fn.__name__,fn())
