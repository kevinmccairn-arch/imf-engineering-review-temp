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
    prev="4c38848aa0ddbfdba89f0e267e7ab5933a687a5a"
    wh="7b80c3889dc6915adeb2b01468aa5accf3ca5b36fcbe2d2930f439333ab9b788"
    items=[]
    for n,last,expected in [
        ("170","07b8440506aa09c6ae4ef0055f1d5549d6294d2c","32c79eec458f464bcbfd4dd3e0c2982f1d1ff4a81792366219cbe8749c53e09f"),
        ("170_part2","a336cf47c2b8e54e021ab058ad453e67f7e45fa7","d6dba64853cf28df88393ea41a2d46fb40144e3607bb5a5de2b0466a56e2ca31"),
        ("170_part3","816ae13a6a7da921fca93bdbdb56998e06744172","5e20660bee7a9a6843ea5031a18e73d8d30c239f705834516c48d48d5b7cab7a")]:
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
            assert digest(get('round170_worker.py'))==wh==j.get('worker_sha256',wh) and j['all_ok']
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round170_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import research_round158 as p, round170_worker as w
        import sqlite3, threading, concurrent.futures

        a,ids,X,Y,*_=p._setup_store(root,"export","fixture",origin=0.,n_facts=4)
        z=np.eye(4)[0]
        for i in (1,2):
            r=w.unified_staged_worker_v170(*a,"S",f"op{i}",0,i,i-1,z,.3*z,X,Y,ids)
            assert r["decision"]=="accept"
        with contextlib.closing(sqlite3.connect(a[2])) as db:
            head=json.loads(db.execute("select record_json from publications where version=2").fetchone()[0])["event_hash"]
        for case in ("intact","tail_bound","tail_defaults","vid_mismatch","wrong_fid","wrong_session"):
            src=str(root/(case+".sqlite"))
            dest=str(root/(case+"_out.sqlite"))
            with contextlib.closing(sqlite3.connect(a[2])) as db, contextlib.closing(sqlite3.connect(src)) as copy:
                db.backup(copy)
                if case.startswith("tail"):
                    copy.execute("DELETE FROM publications WHERE version=2")
                if case=="vid_mismatch":
                    copy.execute("UPDATE publications SET vid=17 WHERE version=2")
                if case=="wrong_fid":
                    copy.execute("UPDATE publications SET fid=2 WHERE version=2")
                if case=="wrong_session":
                    copy.execute("UPDATE publications SET session_id='other' WHERE version=1")
                copy.commit()
            w.init_outbox_db_v169(dest,4,4)
            args=() if case=="tail_defaults" else (2,head,"S")
            try:
                print(case,w.export_journal_to_outbox_v170(src,dest,4,*args))
            except ValueError as exc:
                print(case,"refused",exc)
            with contextlib.closing(sqlite3.connect(dest)) as ob:
                print("state,outbox,events",tuple(ob.execute("SELECT count(*) FROM "+table).fetchone()[0] for table in ("kv_state","outbox","mixed_events")))
        # Enumerate every subset with ties, negative scores, nonzero quantization error and a valid radius.
        x=np.array([-.8,.1,.1,-.2,.3,-.4,.3,.9,-.5,-.5,.01,.9])[:,None]
        q=np.ones(1)
        approx=np.round(x[:,0]*4)/4
        radii=np.abs(approx-x[:,0])
        trials=0
        for bits in range(1<<len(x)):
            mask=(bits & (1<<np.arange(len(x))))!=0
            ids=np.flatnonzero(mask)
            for k in [1,3,10]:
                got=w.rerank_eligible_only_v170(approx,radii,x,mask,q,k=k,seed_k=k)
                ref=ids[np.lexsort((ids,-x[ids,0]))][:k]
                assert np.array_equal(got,ref)
                trials+=1
        print("exact masked comparisons",trials)
        for label,mask in [("nan",np.array([np.nan]+[0.]*11)),("nonbinary",np.array([-1]+[0]*11))]:
            try:
                print(label,"result",w.rerank_eligible_only_v170(approx,radii,x,mask,q))
            except ValueError as exc:
                print(label,"refused",exc)
