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
    parent="9b17ded9ec1e2d1ea0fe6625489fcb85633c25e1"
    first="2920750d30de809268ff4508142d228d491f630d"
    second="2491308bfe86f788f7ab08571c93f4c678e8e036"
    last="79f7e09187dfcda304ce0e48da8608d865ecde00"
    wh="c9ed9812c7a360c4ebe62a9984bbdc4def0a90dfcfe500d25864e02f7a5c78f3"
    items=[("150_part5",first,parent,"ecfe5c59ff06306ebccac7476a6a3d81c970c3cf3424249071f056f1992af0de",wh,"772ca39f91c85d36ba7181d5fb9861defc81f8e21cfc4b68871fd2544866aea0"),
           ("151",first,parent,"205752bfd39986aff439eaaa50ead481980a1cc9c58b860c49045f25c61510eb",wh,"00cb23d3c92b73c35a81d8b06cae4f8a0fa1737e9a999a69f08f3889cb1c2e03"),
           ("151_part2",second,first,"e06b3de7024a8e2daf67d7dfa32c17e3ff452330f90033b83087fab4f3dff437",wh,"3e7e2af8d9647abf9a5011d902c3d33bb1b929c290e11ff1362faf7e3d7b62e0"),
           ("152",last,second,"e51d6b92635d8742002206ccf32818dc37874518db2e826b5539b58d554b58f6",wh,"ad949055f7df0a4af37f35c448b23241f5c15fc14a4997980fa064697f30de79")]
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
            assert digest(get('round151_worker.py'))==worker_hash==j.get('worker_sha256',wh) and j['all_ok']
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round134_worker','round135_worker','round136_worker','research_round126','round151_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import research_round151 as p, round151_worker as w
        import sqlite3, threading, concurrent.futures
        assert p.run_1_base_validation_before_mutation()['ok']
        proof=digest(b"audit_proof_0.125")
        def setup(name):
            global a,x,ids,X,Y
            a,ids,X,Y,x,y,_=p._setup_store(root,name,name)
            try: p.unified_staged_worker_v134(*a,"S","",0,1,0,x,.3*x,X,Y,ids)
            except ValueError: pass
            p.unified_staged_worker_v135(*a,"S","succ",0,1,0,x,.3*x,X,Y,ids)
            w.unified_staged_worker_v151(*a,"S","other",1,1,0,y,.3*y,X,Y,ids)
        def repair(v=.125,key=proof,hook=None):
            return w.reconstruct_origin_verified_v151(*a[1:],"S",0,v*x,key,hook=hook)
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
import sys,json,os,numpy as np,round151_worker as w
a,cut=json.load(sys.stdin)
if cut.startswith("record_"): setattr(w,cut,lambda *args,**kwargs:os._exit(73))
def stop(stage):
    if stage==cut: os._exit(73)
x=np.eye(4)[0]
ids=np.repeat(np.arange(32),2)
X=np.eye(4)[ids%4]
w.unified_staged_worker_v151(*a,"S","rep",0,2,1,x,.3*x,X,2*X,ids,replaces_prop_id="succ",hook=stop)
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
                    res=w.unified_staged_worker_v151(*a,"S","rep",0,2,1,x,.3*x,X,Y,ids,replaces_prop_id=parent_id)
                    print(parent_id,res,links(),observe())
                except Exception as e: print(parent_id,type(e).__name__,str(e),links(),observe())
        setup("foreign")
        repair()
        def replace(parent_id):
            return w.unified_staged_worker_v151(*a,"S","rep",0,2,1,x,.3*x,X,Y,ids,replaces_prop_id=parent_id)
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
        try: print("unrelated update",w.unified_staged_worker_v151(*a,"S","new",2,1,0,z,.3*z,X,Y,ids))
        except Exception as exc: print("update refused",exc)
        print("after unrelated update",state(),observe())
        # Model loss of one metadata field on the existing foreign-file control.
        with contextlib.closing(sqlite3.connect(a[1])) as db:
            db.execute("delete from store_meta where key='ckpt_sha256'")
            db.commit()
        try: print("missing digest unrelated write",w.unified_staged_worker_v151(*a,"S","new2",2,1,0,z,.3*z,X,Y,ids))
        except ValueError as e: print("missing digest refused",e)
        print("after missing digest",state(),observe())
        reader="""import sys,json,numpy as np,round151_worker as w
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
import os,sys,json,numpy as np,round151_worker as w
a,proof,cut=json.load(sys.stdin)
def hook(stage):
    if stage==cut: os._exit(73)
w.reconstruct_origin_verified_v151(*a[1:],"S",0,np.array([.125,0,0,0]),proof,hook=hook)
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
