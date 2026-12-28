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

        import research_round168 as base, research_round168_part2 as second
        failures=[]
        threading.excepthook=lambda e:failures.append((e.exc_type.__name__,str(e.exc_value)))
        passed=sum(bool(base.test_item_3_immutable_schema()["all_ok"]) for _ in range(50))
        from collections import Counter
        print("conflicting initializer trials",passed,"/ 50 passed",Counter(failures))
        failures.clear()
        for test in (base.test_item_1_incomplete_live_metadata,base.test_item_2_consistent_auth_snapshot,
                     base.test_item_5_observable_drainer_failure,
                     base.test_item_8_min_feasible_penalty_fixture,second.test_item_4_worker_to_outbox_recovery,
                     second.test_item_6_outbox_query_plan):
            result=test()
            print(test.__name__,result if "cases" not in result else [(k,v["ok"]) for k,v in result["cases"].items()])
            assert result.get("ok",result.get("all_ok"))

        print("other thread failures",failures)
        a,ids,X,Y,*_=p._setup_store(root,"live","live",origin=0.,n_facts=16)
        z=np.eye(4)[2]
        assert w.unified_staged_worker_v168(*a,"S","A",2,1,0,z,.3*z,X,Y,ids)["decision"]=="accept"
        def auth(flag):
            return w.update_eligibility_atomic_v166(a[1],"S",2,flag,"eligible" if flag else "revoked","test")
        def probe(label,path):
            try:
                r=w.retrieve_consistent_read_v168(a[3],str(path),"S",z)
                print(label,"auth_rev",r["auth_rev"],"top",r["results"][0])
            except ValueError as exc:
                print(label,"refused",exc)
        with contextlib.closing(sqlite3.connect(a[1])) as db:
            assert db.execute("PRAGMA journal_mode=WAL").fetchone()[0]=="wal"
        print("grant",auth(1))
        stale=root/"stale.sqlite"
        with contextlib.closing(sqlite3.connect(a[1])) as src,contextlib.closing(sqlite3.connect(stale)) as dst:
            src.backup(dst)
        import inspect
        read=w.retrieve_consistent_read_v168
        lines,start=inspect.getsourcelines(read)
        point=start+next(i for i,l in enumerate(lines) if "blocked: set" in l)
        def pause(frame,event,arg):
            if frame.f_code is read.__code__ and event=="line" and frame.f_lineno==point:
                print("revoke during snapshot",auth(0))
            return pause
        sys.settrace(pause)
        try:
            probe("during",a[1])
        finally:
            sys.settrace(None)
        probe("after",a[1])
        probe("pre-revocation replica after revocation",stale)
        for case,sql in [("no_dim","DELETE FROM outbox_meta WHERE key='dim'"),
                         ("empty_meta","DELETE FROM outbox_meta")]:
            path=str(root/(case+".sqlite"))
            w.init_outbox_db_v168(path,2,4)
            w.enqueue_outbox_mutation_v167(path,"X",0,1,z)
            w.drain_outbox_exact_once_v167(path)
            with contextlib.closing(sqlite3.connect(path)) as db:
                db.execute(sql)
                db.commit()
            try:
                w.init_outbox_db_v168(path,2,1)
                print(case,"reopened as 1D")
                print("added",w.enqueue_outbox_mutation_v167(path,"Y",0,2,np.array([.6])))
                w.drain_outbox_exact_once_v167(path)
            except Exception as exc:
                print(case,type(exc).__name__,str(exc))
            for d in (1,4):
                try:
                    w.verify_and_replay_mixed_ledger_v166(np.zeros((2,d)),path,d)
                    print(case,"replayed",d)
                except ValueError as exc:
                    print(case,"refused replay",d,exc)
        for val in [.04,.0400004]:
            m=np.array([.2,.11,val]+[-.1]*197)
            out=w.compute_min_feasible_penalty_v168(m)
            print("margin",val,out,"losses using returned penalty",int((m>out["min_feasible_c"]).sum()))
