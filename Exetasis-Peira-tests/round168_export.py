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
    prev="e84a1008272d58fba9704853318677df6a60f9fb"
    wh="c7ad20a91e1357799e470aaea0ac386cf625be49b430bde355b69a3e0e31a8d8"
    items=[]
    for n,last,expected in [
        ("168","73526380a5e023f6cb3f06c859af4bf427ebcb45","c56685d16eaad138a283f781172625c78d25e9b9dc9176fd6be0987fa844f6fd"),
        ("168_part2","9f831fc75e2c2f392b4d98513c390a53cd6c2232","9fd4eef7cd56b625a50c91c9d907af5a58da7450b078a1d0a077193ac656ebc0"),
        ("168_part3","b3a41c6b41405a4be0fd8370b6e96263060bf535","6ca310da113a8b6dab69cf6c7ee29b3e13db2d3f8345106e33bd62b15ea525c6")]:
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
            assert digest(get('round168_worker.py'))==wh==j.get('worker_sha256',wh) and j['all_ok']
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round168_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import research_round158 as p, round168_worker as w
        import sqlite3, threading, concurrent.futures

        import inspect, research_round168_part2 as second
        a, ids, X, Y, *_ = p._setup_store(root,"later","later-store",origin=0.,n_facts=4)
        ob=str(root/"export.sqlite")
        w.init_outbox_db_v168(ob,4,4)
        z=np.eye(4)[0]
        src=inspect.getsource(second.test_item_4_worker_to_outbox_recovery)
        code=src.split('code = r"""')[1].split('"""')[0] % str(root)
        rc=subprocess.run([sys.executable,"-B","-c",code],
            input=json.dumps([a,z.tolist(),(.3*z).tolist(),X.tolist(),Y.tolist(),ids.tolist()]),text=True).returncode
        print("after journal",rc)
        assert rc==73
        for i in (2,1):
            r=w.unified_staged_worker_v168(*a,"S",f"op{i}",0,i,i-1,z,.30*z,X,Y,ids)
            mv=w.VersionedProvisionalMemoryV2.load_state(json.loads(Path(a[4]).read_text()))
            print("worker",i,r,"current",float(mv.mem[0][0]))
        with contextlib.closing(sqlite3.connect(a[2])) as db:
            for ver,rec in db.execute("SELECT version,record_json FROM publications ORDER BY version"):
                print("journal",ver,json.loads(rec).get("committed_value"))
        print("unassisted drain",w.drain_outbox_exact_once_v167(ob))
        # Model the Part 2 exporter when both requests have already committed.
        for i in (1,2):
            w.enqueue_outbox_mutation_v167(ob,f"op{i}",0,i,np.asarray(mv.mem[0],dtype=np.float64))
        print("exported",w.drain_outbox_exact_once_v167(ob))
        with contextlib.closing(sqlite3.connect(ob)) as db:
            print("history",[(seq,json.loads(row)["value"]) for seq,row in db.execute("SELECT seq,payload_json FROM mixed_events ORDER BY seq")])
        vals,revs,_,_=w.verify_and_replay_mixed_ledger_v166(np.zeros((4,4)),ob,4,expected_seq=2)
        print("replayed",float(vals[0,0]),revs)
