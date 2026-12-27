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
    parent="789ae9f2a36e925d37682708ce87d0d5b9b3cb8c"
    items=[("136","7ca442ddaa7757fb1b096ab26b8ffa91fdb73f24","988e4692a754f62661222c538597a3644fa66b2f6eb39b7dc4528a3540dbf73f"),
           ("136_part2","ba01f1390ffbdc245af7f2dd6ff81e67a08759c0","c834810830880cb62094df5869bc9be2f44f351ade2f25a03a2d699e92176daf"),
           ("136_part3","c7c521d70bfb246c370450c914f295b4396238db","4e32103247b02d3d49c51ddade0562e8cb36a00c4a54d17eb0e609919cdeb3cf")]
    hashes=["7733d060fb3de1a4373dc76cd4f98ee54f1d266d9103f58aec7d7f2de1bbfd7b","507e1aa0a84e1abce0126724204b6f831b2f27601a5f91e4ccb7410d050313f7","5eba02b5ce4e387215a243ca6a294a7c93b3b2ee7dcbc5bc61ff22d1b51e806c"]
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
            assert digest(get('round136_worker.py'))=='08449a3090e8e03a5681b62f91e2d8c12ad591e61a7ddfe505a824735f33d3c3'
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['research_round126','round136_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import research_round136 as r
        print(r.run_2_repair_legacy_corrupted_memory())
        print(r.run_3_dim_and_fp32_range_before_reserve())
        print(r.run_1_post_drain_reload_and_120_crashes())
