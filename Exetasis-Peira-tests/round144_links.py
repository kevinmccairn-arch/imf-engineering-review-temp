"""Pass the Git repository path. The tests run against archived source in a temporary store."""
import sys, subprocess, tempfile, json, sqlite3, contextlib, hashlib
from pathlib import Path
import numpy as np

child="""
import os,sys,json,numpy as np,research_round144_part2 as q
a,pid,sign=json.load(sys.stdin)
worker=q.unified_staged_worker_v144
def cut(*args,**kwargs):
    result=worker(*args,**kwargs)
    print(result['decision'],flush=True)
    os._exit(73)
q.unified_staged_worker_v144=cut
ids=np.repeat(np.arange(32),2)
X=np.eye(4)[ids%4]
x=X[0]
q._run_with_atomic_provenance(a,'S',pid,'succ',0,2,1,x,sign*.3*x,X,2*X if sign>0 else 0*X,ids,.125*x)
"""
with tempfile.TemporaryDirectory() as td:
    root=Path(td)
    for name in ['round134_worker','round135_worker','round136_worker','research_round126','round144_worker','research_round124','manifold_v1','manifold_v2','research_round144','research_round144_part2']:
        (root/(name+'.py')).write_bytes(subprocess.check_output(['git','-C',sys.argv[1],'show','e96fbb9c5c897bf89ee01682dc1a76ed67a1b024:'+name+'.py']))
    sys.path.insert(0,td)
    import research_round144 as p, research_round144_part2 as q
    import round144_worker as w
    a,x=p._setup_damaged_0125(root,"links")
    proof=hashlib.sha256(b"audit_proof_0.125").hexdigest()
    def repair(key):
        return w.reconstruct_origin_verified_v144(*a[1:],"S",0,.125*x,key)
    def state():
        m=w.VersionedProvisionalMemoryV2.load_state(json.loads(Path(a[4]).read_text()))
        st=w.ImmutableIndexStoreV2.load_checkpoint(a[3])
        return float(m.mem[0][0]),float(st._Y[0,0]),st._version
    repair(proof)
    for pid,sign in [('r_harm',-1),('r_help',1)]:
        proc=subprocess.run([sys.executable,"-B","-c",child],cwd=td,input=json.dumps([a,pid,sign]),capture_output=True,text=True)
        assert proc.returncode==73,proc.stderr
        with contextlib.closing(sqlite3.connect(a[1])) as db:
            print("exit",proc.returncode,pid,proc.stdout.strip(),db.execute("select status from proposals where prop_id=?",(pid,)).fetchall(),"link tables",db.execute("select count(*) from sqlite_master where name='replacement_links'").fetchone()[0],state())
    ids=np.repeat(np.arange(32),2)
    X=np.eye(4)[ids%4]
    for source in ("succ","unrelated"):
        res=q._run_with_atomic_provenance(a,"S","r_help",source,0,2,1,x,.3*x,X,2*X,ids,.125*x)
        with contextlib.closing(sqlite3.connect(a[1])) as db:
            print("retry",db.execute("select new_prop_id,replaces_prop_id,decision from replacement_links").fetchall(),state())
    print("same proof",repair(proof),state())
    print("new proof, old origin",repair(hashlib.sha256(b"second label").hexdigest()),state())
