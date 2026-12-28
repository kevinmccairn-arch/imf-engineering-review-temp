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
    prev="816ae13a6a7da921fca93bdbdb56998e06744172"
    wh="e9eda7b3985fa8af189dbf73d35687b116e35c928c6e1c81b15dcfb84cea21bc"
    rev="781a2e31722dc31c3d17e0d09836839cc78a88eb"
    items=[("171",rev,prev,"14f3f6f3db348fec6bbdd26963f4eeb37d106b85aafe52921ca17f8f941fb4cb"),
           ("171_part2",rev,prev,"0302d7592af79eed4223b840947fb36e1908acd8fcb726df9b430bf6da632ef5")]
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
            assert digest(get('round171_worker.py'))==wh==j.get('worker_sha256',wh) and j['all_ok']
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round171_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import research_round158 as p, round171_worker as w
        import sqlite3, threading, concurrent.futures

        import research_round171 as run
        for fn in (run.test_export_integrity,run.test_malformed_masks):
            res=fn()
            print(res)
            assert res["all_ok"]
        a,ids,X,Y,*_=p._setup_store(root,"export","fixture",origin=0.,n_facts=4)
        z=np.eye(4)[0]
        for i in (1,2):
            r=w.unified_staged_worker_v171(*a,"S",f"op{i}",0,i,i-1,z,.3*z,X,Y,ids)
            assert r["decision"]=="accept"
        with contextlib.closing(sqlite3.connect(a[2])) as db:
            head=json.loads(db.execute("select record_json from publications where version=2").fetchone()[0])["event_hash"]
        for case in ("intact","tail_bound","tail_defaults","vid_mismatch","wrong_fid","wrong_session","fractional_vid","conflict","tail_optout"):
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
            if case=="conflict":
                w.enqueue_outbox_mutation_v167(dest,"op2",1,1,z)
                w.drain_outbox_exact_once_v167(dest)
                print("pre-existing op2 state,outbox,events (1,1,1)")
            args=(None,None,None,False) if case=="tail_optout" else () if case=="tail_defaults" else (2,head,"S")
            try:
                print(case,w.export_journal_to_outbox_v171(src,dest,4,*args))
            except (ValueError,RuntimeError) as exc:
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
                got=w.rerank_eligible_only_v171(approx,radii,x,mask,q,k=k,seed_k=k)
                ref=ids[np.lexsort((ids,-x[ids,0]))][:k]
                assert np.array_equal(got,ref)
                trials+=1
        print("exact masked comparisons",trials)
        for label,mask in [("nan",np.array([np.nan]+[0.]*11)),("nonbinary",np.array([-1]+[0]*11))]:
            try:
                print(label,"result",w.rerank_eligible_only_v171(approx,radii,x,mask,q))
            except (ValueError,RuntimeError) as exc:
                print(label,"refused",exc)
        # Extract the standalone NumPy baseline without Linux-only kernel imports.
        import ast
        tree=ast.parse(script)
        tree.body=[f for f in tree.body if isinstance(f,ast.FunctionDef) and f.name=="_opt_fp32_topk"]
        exec(compile(tree,"baseline","exec"))
        for n in range(11,100):
            scores=np.zeros((n,1),dtype=np.float32)
            scores[-1]=1
            ids=np.arange(n)
            expected=ids[np.lexsort((ids,-scores[:,0]))][:10]
            got=_opt_fp32_topk(scores,ids,np.ones(1,dtype=np.float32))
            if not np.array_equal(expected,got):
                print("cutoff tie",n,"expected",expected,"got",got)
                break
        else:
            print("no tie disagreement observed")
