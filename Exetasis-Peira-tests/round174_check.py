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
    wh="4265a1c1a79b01d27ce51870a04c169ed602dadcc2fde82d4ea642444e141dd6"
    chain=["5c1920bdaa7ed72e961d25c370ec9fe00f9f37ff","eb0b33bfdc7110d197d5066e480e18fd1354e4f9","df064dcc88db28371065043e80737d063e0faae2","2cf258597b5fdf774b1fa899239e83d0c439373a"]
    items=[(name,chain[i],chain[i-1]) for name,i in zip(["174","174_part2","174_part3","174_part4","174_part5"],[1,1,1,2,3])]
    print(sys.platform,sys.version,np.__version__,os.getenv('OPENBLAS_NUM_THREADS'))
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        for n,rev,parent in items:
            base=f"runs_v3/research_round{n}/"
            raw=get(base+"results.json")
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
            assert digest(get('round174_worker.py'))==wh==j.get('worker_sha256',wh) and j['all_ok']
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round174_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import research_round158 as p, round174_worker as w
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
                print(case,w.export_journal_to_outbox_v174(src,dest,4,*args))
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
        from round174_worker import AuthBoundCompactCacheV174 as AuthBoundCompactCache
        cache=AuthBoundCompactCache()
        def read(obj,session):
            ids,g,r=obj.query(a[3],a[1],session,z.astype(np.float32),k=1)
            return ids.tolist(),g,r
        w.update_eligibility_atomic_v166(a[1],"S",0,1,"eligible","initial")
        print("before",read(cache,"S"))
        backup=str(root/"stale.sqlite")
        with contextlib.closing(sqlite3.connect(a[1])) as live,contextlib.closing(sqlite3.connect(backup)) as copy:
            live.backup(copy)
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
            print("missing state retry",w.export_journal_to_outbox_v174(a[2],dest,4,2,head,"S"))
        except ValueError as exc:
            print("missing state refused",exc)
        with contextlib.closing(sqlite3.connect(dest)) as db:
            print("state rows after retry",db.execute("select count(*) from kv_state").fetchone()[0])

        print("stale authority, default",cache.query_with_meta(a[3],backup,"S",z.astype(np.float32),k=1))
        print("stale authority, floor",cache.query_with_meta(a[3],backup,"S",z.astype(np.float32),k=1,min_auth_rev=3))
        with contextlib.closing(sqlite3.connect(a[1])) as db:
            n=db.execute("UPDATE proposals SET target_rev=17 WHERE prop_id='op2'").rowcount
            db.commit()
            assert n==1
        for label,c in (("warm",cache),("cold",AuthBoundCompactCache())):
            print("altered proposal",label,c.query_with_meta(a[3],a[1],"B",z.astype(np.float32),k=1,min_auth_rev=3))
        print("one-sided exact upper",1-.05**(1/447),"hit rate",420/859)
        import research_round174 as r
        for fn in [r.test_item1_pair_verification,r.test_item2_actual_fact_revisions,r.test_item3_kv_state_reconciliation,r.test_item4_warm_cache_handoffs]:
            d=root/fn.__name__
            d.mkdir()
            result=fn(d)
            print(fn.__name__,result)
            assert result['ok']
