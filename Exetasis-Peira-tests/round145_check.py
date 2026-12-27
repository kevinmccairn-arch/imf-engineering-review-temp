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
    parent="e96fbb9c5c897bf89ee01682dc1a76ed67a1b024"
    first="29ff1565bbb7c5f0f1fda071a3727aa3cb7173e7"
    second="e010b76d57e81342ae1048c2daaaa40a5bcea2a0"
    last="f9e77d0aa50928967c91fc3c61f03afb75074e3d"
    wh="3df98e3f8040367d15a88aabcb81054867fdf965fc00e21306f273cf4069f94d"
    items=[("145",first,parent,"b9866383b1cd3f51af22daf5cabafb432d3b571450afb30d8651113c00c80e1a",wh,"add4a4f2240601ae021d59c057a24423c2b4bf916ebfbd2ff0a7f26a3970c41e"),
           ("145_part2",second,first,"9971043f2509bd2a9aeeaf252f1d726ac50b22c061ee2b58e26b0daa62e3b5cc",wh,"72f37726dab96262dda0327b5af53a09a10eb788abd0d7f17b043b653d08c973"),
           ("145_part3",last,second,"35ae4294c40312a6af501ecba77b796553d9a8de949c7c7475fe0384ca6a9540",wh,"8e5c162b4138b46a68006b1d71e5d33fb0201f3ab56d7400dd45673b153e62f1")]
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
            assert digest(get('round145_worker.py'))==worker_hash==j.get('worker_sha256',wh) and j['all_ok']
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round134_worker','round135_worker','round136_worker','research_round126','round145_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import research_round145 as p, research_round145_part2 as q, round145_worker as w
        import sqlite3, threading, concurrent.futures
        for fn in (p.run_1_new_proof_rollback_blocked,p.run_2_swapped_and_empty_db_rejected,p.run_3_immutable_provenance,q._run_4_edge_cases):
            assert fn()["ok"]
        proof=digest(b"audit_proof_0.125")
        def setup(name):
            global a,x,ids,X,Y
            a,ids,X,Y,x=p._setup_damaged(root,name,name)
        def repair(v=.125,key=proof,hook=None):
            return w.reconstruct_origin_verified_v145(*a[1:],"S",0,v*x,key,hook=hook)
        def read(db=None):
            return w.retrieve_eligible_top_k(a[3],db or a[1],"S",np.array([1.,1.,0.,0.]))[0]
        def state():
            m=w.VersionedProvisionalMemoryV2.load_state(json.loads(Path(a[4]).read_text()))
            st=w.ImmutableIndexStoreV2.load_checkpoint(a[3])
            return float(m.mem[0][0]),float(st._Y[0,0]),st._version
        def conflict():
            try: repair(.875)
            except ValueError: return
            raise AssertionError("conflict accepted")
        setup("stale")
        old=Path(a[3]).read_bytes()
        print("before",read())
        repair()
        print("after",read())
        Path(a[3]).write_bytes(old)
        print("old checkpoint restored with current sidecar and DB",read())
        setup("pending")
        def stop(stage):
            if stage=="after_recon_idx": raise InterruptedError
        try: repair(hook=stop)
        except InterruptedError: pass
        print("pending before",state())
        repair(.875,digest(b"second proof"))
        print("after second proof",state(),read())
        try: repair()
        except ValueError as exc: print("original retry",str(exc)[:45])
        with contextlib.closing(sqlite3.connect(a[1])) as db:
            print("intents",db.execute("select status,origin_json from origin_reconstructions").fetchall())
        setup("healthy")
        print("healthy fact 1 before",read())
        w.reconstruct_origin_verified_v145(*a[1:],"S",1,.875*x,digest(b"first label"))
        print("healthy fact 1 after unsolicited repair",read())
        reader="""import sys,json,numpy as np,round145_worker as w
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
import os,sys,json,numpy as np,round145_worker as w
a,proof,cut=json.load(sys.stdin)
def hook(stage):
    if stage==cut: os._exit(73)
w.reconstruct_origin_verified_v145(*a[1:],"S",0,np.array([.125,0,0,0]),proof,hook=hook)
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
