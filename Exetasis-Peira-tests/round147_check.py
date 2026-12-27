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
    parent="d1d25895db2e1bcb71da109dc4c0240085fabe86"
    first="b51db316ca0547d5ef2b66d303934ec44e3d2b0e"
    second="7bd51b2cdbbd678396768da9a65b90b5d9597b57"
    wh="2c9f10ccd8342f9841f17a26733edcef57c47c792dc7c8e0a3b3cc99d31df53e"
    items=[("147",first,parent,"af3b1006227a69dd1e30400ccc7ad975669cc2473c160383d4e2ccbb0123bf4e",wh,"30e06de949eabeff084c096841577406faa9d7682ead5756a86cf26801b17ee7"),
           ("147_part2",second,first,"b341fa69bf60eefc2d6d9c4fe200cb4b8a574aab30cc2051a02bf72e52a51cee",wh,"2bec47b832ac9af65eb6eec362a5f6801c1886a75cd83d5d019caf8a56e570ab")]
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
            assert digest(get('round147_worker.py'))==worker_hash==j.get('worker_sha256',wh) and j['all_ok']
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round134_worker','round135_worker','round136_worker','research_round126','round147_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import research_round147 as p, round147_worker as w
        import sqlite3, threading, concurrent.futures
        assert p.run_1_same_version_foreign_ckpt()['ok'] and p.run_2_repeated_incident_and_r146_provenance()['ok']
        proof=digest(b"audit_proof_0.125")
        def setup(name):
            global a,x,ids,X,Y
            a,ids,X,Y,x=p._setup_damaged(root,name,name)
        def repair(v=.125,key=proof,hook=None):
            return w.reconstruct_origin_verified_v147(*a[1:],"S",0,v*x,key,hook=hook)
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
import sys,json,os,numpy as np,round147_worker as w
a,which,proof=json.load(sys.stdin)
setattr(w,which,lambda *args,**kwargs:os._exit(73))
x=np.eye(4)[0]
if which=='record_store_ckpt_state':
    w.reconstruct_origin_verified_v147(*a[1:],"S",0,.125*x,proof)
else:
    ids=np.repeat(np.arange(32),2)
    X=np.eye(4)[ids%4]
    w.unified_staged_worker_v147(*a,"S","rep",0,2,1,x,.3*x,X,2*X,ids,replaces_prop_id="succ")
"""
        def exit_before(which):
            assert subprocess.run([sys.executable,"-B","-c",code],cwd=td,input=json.dumps([a,which,proof]),text=True).returncode==73
        setup("publication")
        old=Path(a[3]).read_bytes()
        exit_before("record_store_ckpt_state")
        print("after exit before digest",state(),observe())
        print("retry",repair(),observe())
        Path(a[3]).write_bytes(old)
        print("restored pre-repair file after exit and retry",state(),observe())
        setup("links")
        repair()
        exit_before("record_replacement_link_immutable")
        for parent_id in ["succ","unrelated"]:
            print("retry with",parent_id,w.unified_staged_worker_v147(*a,"S","rep",0,2,1,x,.3*x,X,Y,ids,replaces_prop_id=parent_id))
            with contextlib.closing(sqlite3.connect(a[1])) as db:
                print("status",db.execute("select status from proposals where prop_id='rep'").fetchone(),"link tables",db.execute("select count(*) from sqlite_master where name='replacement_links'").fetchone()[0])
        reader="""import sys,json,numpy as np,round147_worker as w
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
import os,sys,json,numpy as np,round147_worker as w
a,proof,cut=json.load(sys.stdin)
def hook(stage):
    if stage==cut: os._exit(73)
w.reconstruct_origin_verified_v147(*a[1:],"S",0,np.array([.125,0,0,0]),proof,hook=hook)
"""
        for cut in ["after_recon_mem","after_recon_idx","after_recon_journal"]:
            for i in range(10):
                setup(cut+str(i))
                assert subprocess.run([sys.executable,"-B","-c",child],cwd=td,input=json.dumps([a,proof,cut]),text=True).returncode==73
                before=state()
                conflict()
                assert state()==before and (isinstance(observe(),str) or read()["fact_id"]==1) and not w.get_row_eligibility(a[1],"S",0)["eligible"]
                repair()
                conflict()
                assert state()==(.125,.125,3) and read()["fact_id"]==1
                with contextlib.closing(sqlite3.connect(a[2])) as c:
                    assert c.execute("select count(*) from publications").fetchone()[0]==3
            print(cut,"10/10 pending and done conflicts rejected, exact retry OK")
