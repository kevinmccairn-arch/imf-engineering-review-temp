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

        proof=digest(b"audit_proof_0.125")
        def setup(name):
            global a,x,ids,X,Y
            a,ids,X,Y,x,y,_=p._setup_store(root,name,name)
            p._seed_legacy_corrupt(a,ids,X,Y,x,y)
        def repair(v=.125,key=proof,hook=None):
            return w.reconstruct_origin_verified_v166(*a[1:],"S",0,v*x,key,hook=hook)
        def read(db=None):
            return w.retrieve_eligible_top_k(a[3],db or a[1],"S",np.array([1.,1.,0.,0.]))[0]
        def state():
            m=w.VersionedProvisionalMemoryV2.load_state(json.loads(Path(a[4]).read_text()))
            st=w.ImmutableIndexStoreV2.load_checkpoint(a[3])
            return float(m.mem[0][0]),float(st._Y[0,0]),st._version
        def conflict():
            try: repair(.875,digest(b'competing'))
            except ValueError: pass
            else: raise AssertionError('competing proof accepted')
            try: repair(.875)
            except ValueError: return
            raise AssertionError("conflict accepted")
        setup("stale")
        old=Path(a[3]).read_bytes()
        repair()
        Path(a[3]).write_bytes(old)
        try: read()
        except ValueError as e: print("stale refused",e)
        else: raise AssertionError("stale accepted")
        def observe():
            try: return read()
            except ValueError as e: return str(e)
        code="""
import sys,json,os,numpy as np,round166_worker as w
a,cut=json.load(sys.stdin)
if cut.startswith("record_"): setattr(w,cut,lambda *args,**kwargs:os._exit(73))
def stop(stage):
    if stage==cut: os._exit(73)
x=np.eye(4)[0]
ids=np.repeat(np.arange(32),2)
X=np.eye(4)[ids%4]
w.unified_staged_worker_v166(*a,"S","rep",0,2,1,x,.3*x,X,2*X,ids,replaces_prop_id="succ",hook=stop)
"""
        for cut in ["before_ckpt_replace","before_ckpt_meta","after_stage_saved","after_idx_save","after_journal","record_store_ckpt_state"]:
            setup(cut)
            repair()
            assert subprocess.run([sys.executable,"-B","-c",code],cwd=td,input=json.dumps([a,cut]),text=True).returncode==73
            def links():
                with contextlib.closing(sqlite3.connect(a[1])) as db:
                    try: return db.execute("select replaces_prop_id,decision,status from replacement_links where new_prop_id='rep'").fetchall()
                    except sqlite3.OperationalError as e: return str(e)
            print(cut,"before",links())
            for parent_id in ["succ","unrelated"]:
                try:
                    res=w.unified_staged_worker_v166(*a,"S","rep",0,2,1,x,.3*x,X,Y,ids,replaces_prop_id=parent_id)
                    print(parent_id,res,links(),observe())
                except Exception as e: print(parent_id,type(e).__name__,str(e),links(),observe())
        setup("foreign")
        repair()
        def replace(parent_id):
            return w.unified_staged_worker_v166(*a,"S","rep",0,2,1,x,.3*x,X,Y,ids,replaces_prop_id=parent_id)
        print("ordinary",replace("succ"),state())
        st=w.ImmutableIndexStoreV2.load_checkpoint(a[3])
        st._Y[0,0]=.875
        foreign=root/"same_version.npz"
        st.save_checkpoint(str(foreign))
        Path(a[3]).write_bytes(foreign.read_bytes())
        print("substitution detected",observe())
        try: print("retry",replace("succ"))
        except Exception as exc: print("refused",exc)
        print("after retry",state(),observe())
        z=np.eye(4)[2]
        try: print("unrelated update",w.unified_staged_worker_v166(*a,"S","new",2,1,0,z,.3*z,X,Y,ids))
        except Exception as exc: print("update refused",exc)
        print("after unrelated update",state(),observe())
        # Model loss of one metadata field on the existing foreign-file control.
        with contextlib.closing(sqlite3.connect(a[1])) as db:
            db.execute("delete from store_meta where key='ckpt_sha256'")
            db.commit()
        try: print("missing digest unrelated write",w.unified_staged_worker_v166(*a,"S","new2",2,1,0,z,.3*z,X,Y,ids))
        except ValueError as e: print("missing digest refused",e)
        print("after missing digest",state(),observe())
        reader="""import sys,json,numpy as np,round166_worker as w
a=json.load(sys.stdin)
print("ready",flush=True)
print(w.retrieve_eligible_top_k(a[3],a[1],"S",np.array([1.,1.,0.,0.]))[0]["fact_id"],flush=True)
"""
        def pause(stage):
            if stage=="after_recon_mem":
                assert proc.stdout.readline().strip()=="ready"
                try: proc.wait(.2)
                except subprocess.TimeoutExpired: return
                raise AssertionError("reader finished before release")
        for i in range(3):
            setup("reader"+str(i))
            with subprocess.Popen([sys.executable,"-B","-c",reader],cwd=td,stdin=-1,stdout=-1,text=True) as proc:
                # Start the child read only after the repair holds the lock.
                def gate(stage):
                    if stage=="after_recon_mem":
                        proc.stdin.write(json.dumps(a))
                        proc.stdin.close()
                        pause(stage)
                repair(hook=gate)
                assert proc.wait(10)==0 and proc.stdout.readline().strip()=="1"
        print("3/3 readers waited and returned fact 1")
        child="""
import os,sys,json,numpy as np,round166_worker as w
a,proof,cut=json.load(sys.stdin)
def hook(stage):
    if stage==cut: os._exit(73)
w.reconstruct_origin_verified_v166(*a[1:],"S",0,np.array([.125,0,0,0]),proof,hook=hook)
"""
        for cut in ["after_recon_mem","after_recon_idx","after_recon_journal"]:
            failed=0
            for i in range(10):
                setup(cut+str(i))
                assert subprocess.run([sys.executable,"-B","-c",child],cwd=td,input=json.dumps([a,proof,cut]),text=True).returncode==73
                before=state()
                conflict()
                assert state()==before and (isinstance(observe(),str) or read()["fact_id"]==1) and not w.get_row_eligibility(a[1],"S",0)["eligible"]
                try: repair()
                except ValueError as e:
                    failed+=1
                    if not i: print(cut, state(), str(e),observe())
                    continue
                conflict()
                assert state()==(.125,.125,3) and read()["fact_id"]==1
                with contextlib.closing(sqlite3.connect(a[1])) as db:
                    assert dict(db.execute("select key,value from store_meta"))["ckpt_sha256"]==digest(Path(a[3]).read_bytes())
                with contextlib.closing(sqlite3.connect(a[2])) as c:
                    assert c.execute("select count(*) from publications").fetchone()[0]==3
            print(cut,10-failed,"of 10 recovered")
        for scenario in ("writer_first","changed_id","repair_first"):
            setup(scenario)
            assert subprocess.run([sys.executable,"-B","-c",child],cwd=td,input=json.dumps([a,proof,"after_recon_idx"]),text=True).returncode==73
            if scenario=="changed_id":
                with contextlib.closing(sqlite3.connect(a[1])) as db:
                    assert db.execute("update pending_ckpt_intents set op_id='unrelated'").rowcount==1
                    db.commit()
            if scenario=="repair_first": repair()
            try:
                print(scenario,w.unified_staged_worker_v166(*a,"S","new",2,1,0,z,.3*z,X,Y,ids))
                repair()
                repair()
                with contextlib.closing(sqlite3.connect(a[2])) as db:
                    print(scenario,state(),db.execute("select fid,version from publications order by rowid").fetchall())
            except ValueError as e: print(scenario,"blocked",e)
