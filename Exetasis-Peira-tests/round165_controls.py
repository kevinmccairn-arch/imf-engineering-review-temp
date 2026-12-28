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
    prev="006f8bbcdcb71df21771ff971e6f5e1118aa10b6"
    wh="35d8562448162f90eeac149d3e2e1b5819e661205540c515d09fd5200a5b7b3e"
    items=[]
    for n,last,expected in [
        ("165","cd228c624d9621dccd19875ee531514b28465e6a","856a462f40d0bcf39abeb690090e82b051bc614746f015ceac39b861b01c658f"),
        ("165_part2","315b456257bac3108e88c5468bf94910e1b6a107","05ecfe2c2cbe9d7a3c5af08709d3e202397979e297c2e6c3dd9698c39a6cc496"),
        ("165_part3","f6c7535d3fce933562d3d138096473b439eba927","bb0b0e0582ba659505ba563ec4afef4da52bfa4b127b6acd1066ceda35b3d3ed")]:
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
            assert digest(get('round165_worker.py'))==wh==j.get('worker_sha256',wh) and j['all_ok']
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round165_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import research_round158 as p, round165_worker as w
        import sqlite3, threading, concurrent.futures

        import research_round165 as audit
        import gc
        for test in (audit.test_item_1_auth_freshness,audit.test_item_2_strict_mixed_validation,
                     audit.test_item_3_atomic_outbox_recovery,audit.test_item_4_identical_score_distinct_revisions):
            try:
                r=test()
                print(test.__name__,r.get("all_ok",r.get("ok")),r.get("rc_crash","-"))
            except PermissionError as exc:
                print(test.__name__,"native Windows",type(exc).__name__,exc.errno,Path(exc.filename or "").name)
                class CollectBeforeCleanup(tempfile.TemporaryDirectory):
                    def __exit__(self,*args):
                        gc.collect()
                        return super().__exit__(*args)
                audit.tempfile=types.SimpleNamespace(TemporaryDirectory=CollectBeforeCleanup)
                try:
                    r=test()
                    print(test.__name__,"gc before cleanup",r.get("all_ok",r.get("ok")),r.get("rc_crash","-"))
                finally:
                    audit.tempfile=tempfile
            assert r.get("all_ok",r.get("ok"))
            gc.collect()
        # Run the exact outbox child with two pending operations in reverse lexical order.
        import inspect
        src=inspect.getsource(audit.test_item_3_atomic_outbox_recovery)
        child=src.split('child_code = r"""')[1].split('"""')[0]
        dbp=str(root/"two.sqlite")
        with contextlib.closing(sqlite3.connect(dbp)) as db:
            for line in src.splitlines():
                if 'db.execute("CREATE TABLE' in line:
                    db.execute(line.split('"')[1])
        for op,val,revnum,crash in [("Z",.3,1,True),("A",.6,2,True),("A",.6,2,False),("A",.6,2,False)]:
            rc=subprocess.run([sys.executable,"-B","-c",child],input=json.dumps([dbp,op,0,val,revnum,crash]),text=True).returncode
            print("outbox",op,revnum,rc)
            assert rc==(73 if crash else 0)
        with contextlib.closing(sqlite3.connect(dbp)) as db:
            print("outbox revisions", [json.loads(r[0])["rev"] for r in db.execute("select payload_json from mixed_events order by seq")])
        try:
            w.verify_and_replay_mixed_ledger_v165(np.zeros((2,4)),dbp,4,expected_seq=2)
            print("two pending replay accepted")
        except ValueError as exc:
            print("two pending replay refused",exc)
        gc.collect()
        a,ids,X,Y,*_=p._setup_store(root,"auth","auth",origin=0.,n_facts=16)
        z=np.eye(4)[2]
        assert w.unified_staged_worker_v165(*a,"S","p1",2,1,0,z,.3*z,X,Y,ids)["decision"]=="accept"
        snap=str(root/"snap")
        old=str(root/"backup.sqlite")
        with contextlib.closing(sqlite3.connect(a[1])) as db, contextlib.closing(sqlite3.connect(old)) as copy:
            db.execute("INSERT OR REPLACE INTO store_meta VALUES ('auth_rev','1')")
            db.commit()
            db.backup(copy)
        w.capture_pinned_snapshot_v161(a[3],a[1],snap)
        with contextlib.closing(sqlite3.connect(a[1])) as db:
            db.execute("INSERT OR REPLACE INTO row_eligibility(session_id,fact_id,eligible,status,reason) VALUES ('S',2,0,'revoked','fixture')")
            db.execute("INSERT OR REPLACE INTO store_meta VALUES ('auth_rev','2')")
            db.commit()
        for label,path,floor in [("current",a[1],2),("backup",old,2),("backup",old,None),("backup",old,1)]:
            try:
                out=w.retrieve_pinned_snapshot_v165(snap,"S",z,live_stg_p=path,expected_min_auth_rev=floor)
                print(label,"floor",floor,"auth_rev",out["auth_rev"],"revoked returned",any(r["fact_id"]==2 for r in out["results"]))
            except ValueError:
                print(label,"floor",floor,"refused")
        first=("accept",0,{"op":"A","value":[.3,0,0,0],"rev":1})
        for i,(label,second) in enumerate([
            ("valid retry",("idempotent_replay",0,{"op":"A"})),
            ("other fact retry",("idempotent_replay",1,{"op":"A"})),
            ("duplicate op new revision",("accept",0,{"op":"A","value":[.6,0,0,0],"rev":2})),
            ("missing op",("accept",1,{"value":[.6,0,0,0],"rev":1})),
            ("unseen retry",("idempotent_replay",0,{"op":"B"}))]):
            path=str(root/f"case{i}.sqlite")
            head=audit._make_ev_db(path,[first,second])
            try:
                vals,revs,_,_=w.verify_and_replay_mixed_ledger_v165(np.zeros((2,4)),path,4,expected_seq=2,expected_terminal_eh=head)
                print(label,"accepted",revs,vals[:,0].tolist())
            except ValueError as exc:
                print(label,"refused",str(exc))
            gc.collect()
        print("zero loss upper",1-.05**(1/300),"minimum self cosine",(1-.3**2)**.5)
