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
    parent="bf07128de4c917b2b269dcb1436148efa0cca0ff"
    wh="3731d0c5bbf48634e4579217590e364f4d70d85f4015cf8fae6e7253aeba4dc2"
    items=[]
    for n,last,sh,rh in [
        ("157","407d92671288426ce8bd36e2dcc6b7e4949bcd28","361556421d4a9fd5e1b008c1708635095d65d2ff58788dea37016ba45c4cee23","7119d5becc740c51649474ef3f44a58ab094f9f7cdcf89ef4eedf81ea5099a8a"),
        ("157_part2","127c68ef92784c135fd8c08826dcb8c868bdbad0","35be2332808d73d0d998f068554649957140c201298fa574582f007a236e5b9f","b398c8dbe4cd67a6ef4d2aaf1778a7977bc525318fb0ab6f958b4188878a8ae6"),
        ("157_part3","7b930dfc931f4445770eb171e07f9049d206e747","e8129e18651ac2b41e4f573a51978e6a792993b87e4335a863480777d0f31cc6","22b076cb745ec40669ef618c3ca48503572989bb57510aa3e247b37edefbbd00")]:
        items.append((n,last,parent,sh,wh,rh))
        parent=last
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
            assert digest(raw)==expected
            for line in get(base+"MANIFEST.sha256").decode().splitlines():
                h,file=line.split()
                assert digest(get(base+file))==h
            assert digest(script)==j["script_sha256"]
            print(n,"verified parent, manifest, script and result")
            assert digest(script)==script_hash
            parent=rev
            assert digest(get('round157_worker.py'))==worker_hash==j.get('worker_sha256',wh) and j['all_ok']
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round157_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import research_round157 as p, round157_worker as w
        import sqlite3, threading, concurrent.futures

        proof=digest(b"audit_proof_0.125")
        def setup(name):
            global a,x,ids,X,Y
            a,ids,X,Y,x,y,_=p._setup_store(root,name,name)
            p._seed_legacy_corrupt(a,ids,X,Y,x,y)
        def repair(v=.125,key=proof,hook=None):
            return w.reconstruct_origin_verified_v157(*a[1:],"S",0,v*x,key,hook=hook)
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
import sys,json,os,numpy as np,round157_worker as w
a,cut=json.load(sys.stdin)
if cut.startswith("record_"): setattr(w,cut,lambda *args,**kwargs:os._exit(73))
def stop(stage):
    if stage==cut: os._exit(73)
x=np.eye(4)[0]
ids=np.repeat(np.arange(32),2)
X=np.eye(4)[ids%4]
w.unified_staged_worker_v157(*a,"S","rep",0,2,1,x,.3*x,X,2*X,ids,replaces_prop_id="succ",hook=stop)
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
                    res=w.unified_staged_worker_v157(*a,"S","rep",0,2,1,x,.3*x,X,Y,ids,replaces_prop_id=parent_id)
                    print(parent_id,res,links(),observe())
                except Exception as e: print(parent_id,type(e).__name__,str(e),links(),observe())
        setup("foreign")
        repair()
        def replace(parent_id):
            return w.unified_staged_worker_v157(*a,"S","rep",0,2,1,x,.3*x,X,Y,ids,replaces_prop_id=parent_id)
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
        try: print("unrelated update",w.unified_staged_worker_v157(*a,"S","new",2,1,0,z,.3*z,X,Y,ids))
        except Exception as exc: print("update refused",exc)
        print("after unrelated update",state(),observe())
        # Model loss of one metadata field on the existing foreign-file control.
        with contextlib.closing(sqlite3.connect(a[1])) as db:
            db.execute("delete from store_meta where key='ckpt_sha256'")
            db.commit()
        try: print("missing digest unrelated write",w.unified_staged_worker_v157(*a,"S","new2",2,1,0,z,.3*z,X,Y,ids))
        except ValueError as e: print("missing digest refused",e)
        print("after missing digest",state(),observe())
        reader="""import sys,json,numpy as np,round157_worker as w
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
import os,sys,json,numpy as np,round157_worker as w
a,proof,cut=json.load(sys.stdin)
def hook(stage):
    if stage==cut: os._exit(73)
w.reconstruct_origin_verified_v157(*a[1:],"S",0,np.array([.125,0,0,0]),proof,hook=hook)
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
                print(scenario,w.unified_staged_worker_v157(*a,"S","new",2,1,0,z,.3*z,X,Y,ids))
                repair()
                repair()
                with contextlib.closing(sqlite3.connect(a[2])) as db:
                    print(scenario,state(),db.execute("select fid,version from publications order by rowid").fetchall())
            except ValueError as e: print(scenario,"blocked",e)
