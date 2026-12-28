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

        a,ids,X,Y,*_=p._setup_store(root,"later","later-store",origin=0.,n_facts=4)
        z=np.eye(4)[0]
        code="""
import json,os,sys,numpy as np,round169_worker as w
a,ids,X,Y=json.load(sys.stdin)
z=np.eye(4)[0]
def hook(stage):
    if stage=="after_journal":
        os._exit(73)
w.unified_staged_worker_v169(*a,"S","op1",0,1,0,z,.3*z,np.asarray(X),np.asarray(Y),np.asarray(ids),hook=hook)
"""
        rc=subprocess.run([sys.executable,"-B","-c",code],cwd=root,text=True,
            input=json.dumps([a,ids.tolist(),X.tolist(),Y.tolist()])).returncode
        assert rc==73
        print("after journal",rc)
        assert w.unified_staged_worker_v169(*a,"S","op2",0,2,1,z,.3*z,X,Y,ids)["decision"]=="accept"
        with contextlib.closing(sqlite3.connect(a[2])) as db:
            head=json.loads(db.execute("SELECT record_json FROM publications WHERE version=2").fetchone()[0])["event_hash"]
        for case in ("intact","changed_first","tail_missing","wrong_session","bad_second"):
            src=str(root/(case+".sqlite"))
            dest=str(root/(case+"_out.sqlite"))
            with contextlib.closing(sqlite3.connect(a[2])) as db, contextlib.closing(sqlite3.connect(src)) as copy:
                db.backup(copy)
                if case=="changed_first":
                    row=json.loads(copy.execute("SELECT record_json FROM publications WHERE version=1").fetchone()[0])
                    row["committed_value"][0]=.8
                    copy.execute("UPDATE publications SET record_json=? WHERE version=1",(json.dumps(row),))
                if case=="tail_missing":
                    copy.execute("DELETE FROM publications WHERE version=2")
                if case=="wrong_session":
                    copy.execute("UPDATE publications SET session_id='other' WHERE version=1")
                if case=="bad_second":
                    copy.execute("UPDATE publications SET fid=1 WHERE version=2")
                copy.commit()
            print(case)
            try:
                w.verify_and_replay_events_v161(np.zeros((4,4)),src,4,2,head,"S")
                print("source verification passed")
            except ValueError as exc:
                print("source verification refused",str(exc)[:90])
            w.init_outbox_db_v169(dest,4,4)
            try:
                print("export",w.export_journal_to_outbox_v169(src,dest))
                print("retry",w.export_journal_to_outbox_v169(src,dest))
            except ValueError as exc:
                print("export refused",exc)
            with contextlib.closing(sqlite3.connect(dest)) as ob:
                print("state",ob.execute("SELECT fid,rev,val_json FROM kv_state").fetchall(),
                      "history",[json.loads(r[0])["value"][0] for r in ob.execute("SELECT payload_json FROM mixed_events ORDER BY seq")],
                      "pending",ob.execute("SELECT COUNT(*) FROM outbox WHERE status='pending'").fetchone()[0])
        # Quantile regression including ties, adjacent floats and JSON round trips.
        rng=np.random.default_rng(169)
        for trial in range(1000):
            m=rng.normal(size=200)
            m[:10]=[.04,np.nextafter(.04,1.)]*5
            if trial%2: m=np.round(m,1)
            r=json.loads(json.dumps(w.compute_min_feasible_penalty_v169(m)))
            c=r["min_feasible_c"]
            assert (m>c).sum()==r["min_feasible_losses"]<=2
            assert c==0 or (m>np.nextafter(c,0.)).sum()>2
        print("1000 penalty round trips passed")
