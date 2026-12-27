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
    parent="3e4c6cd80c6d803ac62878809b4d611b5c55470c"
    first="01774f7c2f8d919071e94384e5c85310519e6797"
    second="1feec1df7766d9570688e2700df2576df2c6c975"
    last="e96fbb9c5c897bf89ee01682dc1a76ed67a1b024"
    wh="893268f2f6a3fd8d15993bf23bf435bc4cbd504d51e458a334103822e4a2fe56"
    items=[("144",first,parent,"731e8e7b62b80e15f75ee9ce60fffaabce2cec44dc78e7c7e9421d746f6c47f3",wh,"ce33fbad9b521d9370f76b176c9f8af39e216f50c2581ce88f8c5a4b0208c234"),
           ("144_part2",second,first,"ec2d70b30b0a4474a1d63f84f1aa4b1c630c19714fe136a7e30e1b60549a4965",wh,"3c6ea341e9648d49c3b0a16a92eb702ceef2e59858ce6907dab96a0b96bd65fb"),
           ("144_part3",last,second,"7af4d25466f7a028f0998b6fb6562e00cbfb65bca502924d60a44b86b5a00360",wh,"efd3d6662617d1906eeeff3019c44ffb62aa2a5ce2fa5d47436f6be7e1a9db20")]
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
            assert digest(get('round144_worker.py'))==worker_hash==j.get('worker_sha256',wh) and j['all_ok']
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round134_worker','round135_worker','round136_worker','research_round126','round144_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import research_round144 as p, research_round144_part2 as q, round144_worker as w
        import sqlite3, threading, concurrent.futures
        for fn in (p.run_3_missing_db_and_wrong_session,p.run_5_heavily_quarantined_small_index):
            assert fn()["ok"]
        proof=digest(b"audit_proof_0.125")
        def setup(name):
            global a,x
            a,x=p._setup_damaged_0125(root,name)
        def repair(v=.125,key=proof,hook=None):
            return w.reconstruct_origin_verified_v144(*a[1:],"S",0,v*x,key,hook=hook)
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
        setup("other")
        repair()
        other=a[1]
        setup("actual")
        empty=str(root/"empty.db")
        sqlite3.connect(empty).close()
        print("correct",read(),"empty DB",read(empty),"swapped same session",read(other))
        reader="""import sys,json,numpy as np,round144_worker as w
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
import os,sys,json,numpy as np,round144_worker as w
a,proof,cut=json.load(sys.stdin)
def hook(stage):
    if stage==cut: os._exit(73)
w.reconstruct_origin_verified_v144(*a[1:],"S",0,np.array([.125,0,0,0]),proof,hook=hook)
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
