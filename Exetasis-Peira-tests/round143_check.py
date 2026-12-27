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
    parent="f90f14c3b97b8b00e0fcdeaaa1632424ca3bd6e5"
    first="056699b726d348822c76b13dd0caaec103369a4e"
    second="44a7751132684b69204879767c4c6eb0556e6317"
    last="3e4c6cd80c6d803ac62878809b4d611b5c55470c"
    wh="9bf2736ee414f16eabaad2bea6cdfa9fe2d4d250c1e14ab618f0cb83c438e558"
    items=[("143",first,parent,"5e381e0ec2c44ee1413b91fdef397eabc2be6625bbe5d9b6b9f9d5a2c3591027",wh,"d972cc2ab2059084b0d4d8ed8c3af0acd4a76272d28f924e98a6a15708e68261"),
           ("143_part2",second,first,"2481d49e52f1620ee73e29669897b577c505d9b6ee2816c9400ebe8d60100f5b",wh,"7ba72a5309e2c9255ffde37afb939dd3593e58dee28ac8ece286250caf3f9ff2"),
           ("143_part3",last,second,"b35bcd271033ee1112459860bfcf66d22470f61c46ceac81fcd6bf5b1994312d",wh,"b1cfe1bbb0b35daa523dee9b9576a3021237012e32f870afb3a30ba42a8cb52a")]
    print(sys.platform,sys.version,np.__version__,os.getenv('OPENBLAS_NUM_THREADS'))
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        for n,rev,parent,script_hash,worker_hash,expected in items:
            base=f"runs_v3/research_round{n}/"
            raw=get(base+"results.json")
            j=json.loads(raw)
            name=f"research_round{n}.py"
            script=get(name)
            assert git("rev-parse",rev+"^").decode().strip()==j["commit"]==parent
            assert digest(raw)==expected==get(base+"MANIFEST.sha256").decode().split()[0]
            assert digest(script)==j["script_sha256"]
            print(n,"verified parent, manifest, script and result")
            assert digest(script)==script_hash
            parent=rev
            assert digest(get('round143_worker.py'))==worker_hash==j.get('worker_sha256',wh) and j['all_ok']
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round134_worker','round135_worker','round136_worker','research_round126','round143_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import research_round143 as p, research_round143_part2 as q, round143_worker as w
        from unittest.mock import patch
        import sqlite3
        for fn in [p.run_2_missing_eligibility_fail_closed,p.run_3_idempotent_reconstruction_no_rollback,q.run_5_atomic_replacement_provenance]:
            assert fn()['ok']
        proof=digest(b"audit_proof_0.125")
        def setup(name):
            global a,ids,X,Y,x,y
            a,ids,X,Y,x,y=p._setup_damaged_0125(root,name)
        def repair(v=.125,hook=None):
            return w.reconstruct_origin_verified_v143(*a[1:],"S",0,v*x,proof,hook=hook)
        def read(session="S",db=None):
            return w.retrieve_eligible_top_k(a[3],db or a[1],session,x+y)[0]
        def state():
            m=w.VersionedProvisionalMemoryV2.load_state(json.loads(Path(a[4]).read_text()))
            st=w.ImmutableIndexStoreV2.load_checkpoint(a[3])
            return float(m.mem[0][0]),float(st._Y[0,0]),st._version
        setup("missing")
        db=str(root/"absent.db")
        print("baseline",read(),"wrong session",read("wrong"),"absent",read(db=db),"created",Path(db).exists())
        original=w.ImmutableIndexStoreV2.load_checkpoint
        def pause(path):
            old=original(path)
            with patch.object(w.ImmutableIndexStoreV2,"load_checkpoint",original):
                repair()
            return old
        with patch.object(w.ImmutableIndexStoreV2,"load_checkpoint",pause):
            print("interleaved",read())
        print("after",read(),"conflicting completed retry",repair(.875)["replayed"],state())
        setup("pending")
        def stop(stage):
            if stage=="after_recon_idx": raise InterruptedError
        try: repair(hook=stop)
        except InterruptedError: pass
        print("pending",state())
        try: print("conflict",repair(.875))
        except Exception as exc: print(type(exc).__name__)
        print("after conflicting pending retry",state(),w.get_row_eligibility(a[1],"S",0))
        setup("links")
        repair()
        for pid,sign in [('r_harm',-1),('r_help',1)]:
            result=w.unified_staged_worker_v143(*a,"S",pid,0,2,1,x,sign*.3*x,X,Y if sign>0 else np.zeros_like(X),ids)
            with contextlib.closing(sqlite3.connect(a[1])) as c:
                print(pid,result["decision"],"replacement_links tables",c.execute("select count(*) from sqlite_master where name='replacement_links'").fetchone()[0],state())
        child="""
import os,sys,json,numpy as np,round143_worker as w
a,proof,cut=json.load(sys.stdin)
def hook(stage):
    if stage==cut: os._exit(73)
w.reconstruct_origin_verified_v143(*a[1:],"S",0,np.array([.125,0,0,0]),proof,hook=hook)
"""
        for cut in ["after_recon_mem","after_recon_idx","after_recon_journal"]:
            for i in range(10):
                setup(cut+str(i))
                assert subprocess.run([sys.executable,"-B","-c",child],cwd=td,input=json.dumps([a,proof,cut]),text=True).returncode==73
                assert read()["fact_id"]==1 and not w.get_row_eligibility(a[1],"S",0)["eligible"]
                repair()
                assert state()==(.125,.125,3) and read()["fact_id"]==1
                with contextlib.closing(sqlite3.connect(a[2])) as c:
                    assert c.execute("select count(*) from publications").fetchone()[0]==3
            print(cut,"10/10")
