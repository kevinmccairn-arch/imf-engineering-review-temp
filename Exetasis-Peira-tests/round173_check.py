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
    wh="10ea6fbc12228cbd105ba6690034ae25171d2d604cf6e1fc6f82e1c6220065b3"
    chain=["d839b60025fe804434e8a7767dad94e62a583a65","68a8ccb810f0ba0f43dd42ef4da2bf536f5c94c9","5c1920bdaa7ed72e961d25c370ec9fe00f9f37ff"]
    items=[(name,chain[i],chain[i-1]) for name,i in zip(["173","173_part2","173_part3","173_part4","173_part5"],[1,1,2,2,2])]
    print(sys.platform,sys.version,np.__version__,os.getenv('OPENBLAS_NUM_THREADS'))
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        for n,rev,parent in items:
            base=f"runs_v3/research_round{n}/"
            raw=get(base+("results_uncapped.json" if n=="173_part4" else "results.json"))
            j=json.loads(raw)
            name=f"research_round{n}.py"
            script=get(name)
            assert git("rev-parse",rev+"^").decode().strip()==j["commit"]==parent
            print(digest(raw))
            for line in get(base+"MANIFEST.sha256").decode().splitlines():
                h,file=line.split()
                assert digest(get(base+file))==h
            assert digest(script)==j["script_sha256"]
            print(n,"verified parent, manifest, script and result")

            parent=rev
            assert digest(get('round173_worker.py'))==wh==j.get('worker_sha256',wh) and j['all_ok']
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round173_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import research_round158 as p, round173_worker as w
        import sqlite3, threading, concurrent.futures

        a,ids,X,Y,*_=p._setup_store(root,"export","fixture",origin=0.,n_facts=4)
        z=np.eye(4)[0]
        for i in (1,2):
            r=w.unified_staged_worker_v172(*a,"S",f"op{i}",0,i,i-1,z,.3*z,X,Y,ids)
            assert r["decision"]=="accept"
        with contextlib.closing(sqlite3.connect(a[2])) as db:
            head=json.loads(db.execute("select record_json from publications where version=2").fetchone()[0])["event_hash"]
        for case in ("intact","tail_bound","tail_defaults","vid_mismatch","wrong_fid","wrong_session","fractional_vid","conflict","tail_optout","other_history"):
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
                if case=="fractional_vid":
                    copy.execute("UPDATE publications SET vid=2.5 WHERE version=2")
                copy.commit()
            w.init_outbox_db_v169(dest,4,4)
            if case=="other_history":
                for v in (1,2,3):
                    w.enqueue_outbox_mutation_v167(dest,f"other{v}",0,v,v*z)
                w.drain_outbox_exact_once_v167(dest)
                print("pre-existing unrelated IDs, fact 0 already at revision 3")
            if case=="conflict":
                w.enqueue_outbox_mutation_v167(dest,"op2",1,1,z)
                w.drain_outbox_exact_once_v167(dest)
                print("pre-existing op2 state,outbox,events (1,1,1)")
            args=(None,None,None,False) if case=="tail_optout" else () if case=="tail_defaults" else (2,head,"S")
            try:
                print(case,w.export_journal_to_outbox_v173(src,dest,4,*args))
            except (ValueError,RuntimeError,TypeError) as exc:
                print(case,"refused",exc)
            with contextlib.closing(sqlite3.connect(dest)) as ob:
                if case=="other_history":
                    print("state",ob.execute("select * from kv_state").fetchall(),"outbox",ob.execute("select op_id,rev,status from outbox").fetchall())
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
                got=w.rerank_eligible_only_v171(approx,radii,x,mask,q,k=k,seed_k=k)
                ref=ids[np.lexsort((ids,-x[ids,0]))][:k]
                assert np.array_equal(got,ref)
                assert np.array_equal(w.opt_fp32_topk_exact_ties_v172(x[ids],ids,q,k),ref)
                trials+=1
        print("exact masked comparisons",trials)
        for label,mask in [("nan",np.array([np.nan]+[0.]*11)),("nonbinary",np.array([-1]+[0]*11))]:
            try:
                print(label,"result",w.rerank_eligible_only_v171(approx,radii,x,mask,q))
            except (ValueError,RuntimeError,TypeError) as exc:
                print(label,"refused",exc)

        scores=np.zeros((17,1),dtype=np.float32)
        scores[-1]=1
        top=w.opt_fp32_topk_exact_ties_v172(scores,np.arange(17),np.ones(1,dtype=np.float32))
        assert top.tolist()==[16]+list(range(9))
        print("cutoff tie",top)
        from round173_worker import AuthBoundCompactCacheV173 as AuthBoundCompactCache
        cache=AuthBoundCompactCache()
        def read(obj,session):
            ids,g,r=obj.query(a[3],a[1],session,z.astype(np.float32),k=1)
            return ids.tolist(),g,r
        w.update_eligibility_atomic_v166(a[1],"S",0,1,"eligible","initial")
        print("before",read(cache,"S"))
        w.update_eligibility_atomic_v166(a[1],"S",0,0,"revoked","change")
        print("after",read(cache,"S"))
        w.update_eligibility_atomic_v166(a[1],"B",0,1,"eligible","second")
        print("B allowed",read(cache,"B"))
        print("S shared",read(cache,"S"),"S fresh",read(AuthBoundCompactCache(),"S"))

        print("B fact 0 expected revision 2, observed",cache.query_with_meta(a[3],a[1],"B",z.astype(np.float32),k=1))
        b,*_=p._setup_store(root,"second","second-store",origin=0.,n_facts=4)
        for i in range(3):
            w.update_eligibility_atomic_v166(b[1],"S",0,1,"eligible",str(i))
        print("S with unrelated DB",cache.query_with_meta(a[3],b[1],"S",z.astype(np.float32),k=1,min_auth_rev=3))
        dest=str(root/"intact_out.sqlite")
        with contextlib.closing(sqlite3.connect(dest)) as db:
            db.execute("DELETE FROM kv_state WHERE fid=0")
            db.commit()
        try:
            print("missing state retry",w.export_journal_to_outbox_v173(a[2],dest,4,2,head,"S"))
        except ValueError as exc:
            print("missing state refused",exc)
        with contextlib.closing(sqlite3.connect(dest)) as db:
            print("state rows after retry",db.execute("select count(*) from kv_state").fetchone()[0])
        for k in (0,1):
            lo,hi=0.,1.
            for _ in range(70):
                x=(lo+hi)/2
                cdf=(1-x)**485+(485*x*(1-x)**484 if k else 0)
                if cdf>.05: lo=x
                else: hi=x
            print("one-sided exact 95% upper",k,485,hi)
        import research_round173 as r
        for fn in [r.test_item1_cache_isolation,r.test_item2_destination_lineage,r.test_item4_real_fault_boundaries,r.test_item3_concurrent_handoffs]:
            d=root/fn.__name__
            d.mkdir()
            result=fn(d)
            print(fn.__name__,result)
            assert result['ok']
