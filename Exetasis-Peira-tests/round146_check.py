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
    parent="f9e77d0aa50928967c91fc3c61f03afb75074e3d"
    first="dc2dd78aabbcb7e6a1e79c18e030cec2a5912b93"
    second="d1d25895db2e1bcb71da109dc4c0240085fabe86"
    wh="5d4532634d23e2cd654069aa0cc33d91c93c857ec581c0d4a1ac8c946fcb81ea"
    items=[("146",first,parent,"dfb795078ac2b01fb4606ef302968a2af619caf8d9c741614bd46dc840af0f53",wh,"3d393f5bec95885664aa5098872ff538e38c637c7275c2de373c0de8a034e819"),
           ("146_part2",second,first,"8b3a13d3c24bf343bc6a48eae118afab735770fae56b1fe535d1b710f245d1ab",wh,"4e5fa5ede9297bb49f61849e639bee2c19270f990383592ea5334d390190615d")]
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
            assert digest(get('round146_worker.py'))==worker_hash==j.get('worker_sha256',wh) and j['all_ok']
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round134_worker','round135_worker','round136_worker','research_round126','round146_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import research_round146 as p, round146_worker as w
        import sqlite3, threading, concurrent.futures
        assert p.run_2_stale_checkpoint_rejected()['ok']
        proof=digest(b"audit_proof_0.125")
        def setup(name):
            global a,x,ids,X,Y
            a,x,y=p._setup_damaged(root,name,name)
        def repair(v=.125,key=proof,hook=None):
            return w.reconstruct_origin_verified_v146(*a[1:],"S",0,v*x,key,hook=hook)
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
        print("before",read())
        repair()
        print("after",read())
        Path(a[3]).write_bytes(old)
        print("restored without external version call",read())
        setup("healthy")
        try: w.reconstruct_origin_verified_v146(*a[1:],"S",1,.875*x,digest(b"label"))
        except ValueError as e: print("healthy refusal",str(e))
        else: raise AssertionError("healthy accepted")
        setup("second")
        repair()
        with contextlib.closing(sqlite3.connect(a[1])) as db:
            with db:
                db.execute("update row_eligibility set eligible=0,status='unresolved_corrupt',reason='second' where fact_id=0")
        print("simulated second quarantine, original replay",repair(),read())
        try: repair(.25,digest(b"second incident"))
        except ValueError as e: print("fresh repair refused",str(e)[:65])
        setup("substitute")
        w.record_store_ckpt_version(a[1],repair()["ckpt_version"])
        source=p._setup_damaged(root,"source","source")[0]
        w.reconstruct_origin_verified_v146(*source[1:],"S",0,.875*x,digest(b"other"))
        Path(a[3]).write_bytes(Path(source[3]).read_bytes())
        print("other checkpoint, version matched, local sidecar",state(),read())
        reader="""import sys,json,numpy as np,round146_worker as w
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
import os,sys,json,numpy as np,round146_worker as w
a,proof,cut=json.load(sys.stdin)
def hook(stage):
    if stage==cut: os._exit(73)
w.reconstruct_origin_verified_v146(*a[1:],"S",0,np.array([.125,0,0,0]),proof,hook=hook)
"""
        for cut in ["after_recon_mem","after_recon_idx","after_recon_journal"]:
            for i in range(10):
                setup(cut+str(i))
                assert subprocess.run([sys.executable,"-B","-c",child],cwd=td,input=json.dumps([a,proof,cut]),text=True).returncode==73
                before=state()
                conflict()
                assert state()==before and read()["fact_id"]==1 and not w.get_row_eligibility(a[1],"S",0)["eligible"]
                repair()
                conflict()
                assert state()==(.125,.125,3) and read()["fact_id"]==1
                with contextlib.closing(sqlite3.connect(a[2])) as c:
                    assert c.execute("select count(*) from publications").fetchone()[0]==3
            print(cut,"10/10 pending and done conflicts rejected, exact retry OK")
