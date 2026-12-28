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
    prev="f6c7535d3fce933562d3d138096473b439eba927"
    wh="5d619584289425d1925508d6332a7b1b26f0eb628bccbf2ed445b15b1825fa14"
    items=[]
    for n,last,expected in [
        ("166","fd0129654bb52866dd3971c7ca0f9db79730e2cc","fb6c36f5a39632991eeec96096d497d1b36fa2cee144935e5cbfc6c922af249e"),
        ("166_part2","5b4257cfa92a11d96f6168609b13c3f56b93579d","9d16830f4f947dc77058f3a0e25ded0880997bd4358db02f66c04a3c4e54f897"),
        ("166_part3","66031d29beb388b3140cd61995d4637d9b0b6240","96d88a4862e1d7848e822befea5f6c7cbcd09cbe019b59d5017d682e3ec3ca4c"),
        ("166_part4","172a70dc56476bc162a0aed5e09e9e45d8ce7694","c332cf69b036e009d95c027c4a9bebe7c5e4d227c93ca26153704b7107af6865"),
        ("166_part5","616710bc94323f2914a2d26dc3ab4729d7779582","673f2013c5eaa34315597d356c9d0e78edee0a7411a024ae30f8a961316cf1a5"),
        ("166_part6","83f5eb5b713e45c0d9af21d30363f3e2e1235991","c633143e911e9ce6cd96ee76312b45a1fe6d25d5a1e5e0cc5948aad435508e73")]:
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
            assert digest(get('round166_worker.py'))==wh==j.get('worker_sha256',wh) and j['all_ok']
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round166_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import research_round158 as p, round166_worker as w
        import sqlite3, threading, concurrent.futures

        import research_round166 as base, research_round166_part3 as matrix, research_round166_part4 as readers
        for test in (base.test_item_1_chronological_outbox,base.test_item_2_op_identity_binding,base.test_item_3_mandatory_auth_rev):
            r=test()
            print(test.__name__,r.get("all_ok",r.get("ok")))
            assert r.get("all_ok",r.get("ok"))
        add=w.enqueue_outbox_mutation_v166
        drain=w.drain_outbox_chronological_v166
        def new(name):
            path=str(root/(name+".sqlite"))
            w.init_outbox_db_v166(path)
            assert add(path,"Z",0,1,np.array([.3,0,0,0]))
            return path
        def report(path):
            n=drain(path)
            with contextlib.closing(sqlite3.connect(path)) as db:
                print("events",db.execute("SELECT count(*) FROM mixed_events").fetchone()[0],
                      "state",db.execute("SELECT fid,rev,val_json FROM kv_state").fetchall())
            try:
                print("replay revisions",w.verify_and_replay_mixed_ledger_v166(np.zeros((2,4)),path,4)[1])
            except ValueError as e:
                print("replay refused",e)
        for name,fid,revnum,val in [
                ("control",0,2,[.6,0,0,0]),("duplicate_revision",0,1,[.9,0,0,0]),
                ("jump",0,17,[.9,0,0,0]),("short",0,2,[.9]),("negative",-1,1,[.9,0,0,0])]:
            path=new(name)
            try:
                print(name,"added",add(path,"A",fid,revnum,np.array(val)))
            except ValueError as e:
                print(name,"refused",e)
            report(path)

        # Pause one unmodified drainer immediately after fetching pending rows.
        import inspect
        path=new("overlap")
        lines,start=inspect.getsourcelines(drain)
        point=start+next(i for i,l in enumerate(lines) if "for oseq," in l)
        ready=threading.Event()
        resume=threading.Event()
        def pause(frame,event,arg):
            if frame.f_code is drain.__code__ and event=="line" and frame.f_lineno==point and not ready.is_set():
                ready.set()
                assert resume.wait(15)
            return pause
        def slow():
            sys.settrace(pause)
            try:
                return drain(path)
            finally:
                sys.settrace(None)
        with concurrent.futures.ThreadPoolExecutor(1) as pool:
            f=pool.submit(slow)
            assert ready.wait(15)
            try:
                print("second drainer",drain(path))
            finally:
                resume.set()
            print("resumed first drainer",f.result())
        report(path)

        a,ids,X,Y,*_=p._setup_store(root,"split","split",origin=0.,n_facts=16)
        z=np.eye(4)[2]
        def publish(i):
            assert w.unified_staged_worker_v166(*a,"S",f"v{i}",2,i,i-1,z,.3*z,X,Y,ids)["decision"]=="accept"
        publish(1)
        old=w.retrieve_eligible_top_k(a[3],a[1],"S",z,k=1)
        publish(2)
        gen=w.ImmutableIndexStoreV2.load_checkpoint(a[3])._version
        current=w.retrieve_eligible_top_k(a[3],a[1],"S",z,k=1)
        print("split read",old,"later generation",gen,"current",current)

        # Git metadata only, since the pinned source archive has no .git.
        for module,index in [(matrix,2),(readers,3)]:
            module._git_head=lambda: items[index][2]
            with contextlib.redirect_stdout(io.StringIO()) as log:
                rc=module.main()
            print(log.getvalue().replace(td,"[temp]").strip())
            assert rc==0
