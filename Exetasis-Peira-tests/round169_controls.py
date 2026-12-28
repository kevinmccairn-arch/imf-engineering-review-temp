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
    prev="b3a41c6b41405a4be0fd8370b6e96263060bf535"
    wh="8c14dc87d875f3bcf7837f1c92439ffda55f394218a7a250eb0cab6d6b04caf3"
    items=[]
    for n,last,expected in [
        ("169","6ebb643ad8c1eebcdd651b191da8d1ea7d763523","3220cd06e5ca7de3fd67f526198314e6e68d0ef08a7286dae3d73cb6c91e4f33"),
        ("169_part2","cbd5861e0108b4546b56dc17c9a30e6d2eeacb43","435e8074be30de915aa1442337937ecf5831da4f679fbaa89183a3665c07ba34"),
        ("169_part3","4c38848aa0ddbfdba89f0e267e7ab5933a687a5a","7e08f8a04f84020df347a4a88d866653a7ad45b23fe7690d9e48462a00210ec0")]:
        items.append((n,last,prev,expected))
        prev=last
    print(sys.platform,sys.version,np.__version__,os.getenv('OPENBLAS_NUM_THREADS'))
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        for n,rev,parent,expected in items:
            base=f"runs_v3/research_round{n}/"
            raw=get(base+"results.json")
            j=json.loads(raw)
            name=f"research_round{n}.py"
            script=get(name)
            assert git("rev-parse",rev+"^").decode().strip()==j["commit"]==parent
            assert digest(raw)==expected
            for line in get(base+"MANIFEST.sha256").decode().splitlines():
                h,file=line.split()
                assert digest(get(base+file))==h
            assert digest(script)==j["script_sha256"]
            print(n,"verified parent, manifest, script and result")

            parent=rev
            assert digest(get('round169_worker.py'))==wh==j.get('worker_sha256',wh) and j['all_ok']
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round169_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import research_round158 as p, round169_worker as w
        import sqlite3, threading, concurrent.futures

        import research_round169 as base, research_round169_part2 as second
        for test in (base.test_item_1_delayed_export_exact_history,base.test_item_2_concurrent_init_races_100,
                     base.test_item_3_incomplete_schema_recovery,base.test_item_4_live_failover_floor,
                     base.test_item_6_fresh_init_pending_index,base.test_item_8_exact_penalty_precision,
                     second.test_item_5_exception_and_timeout_propagation,second.test_item_6_indexed_vs_unindexed):
            result=test()
            print(test.__name__,result if "cases" not in result else [(k,v["ok"]) for k,v in result["cases"].items()])
