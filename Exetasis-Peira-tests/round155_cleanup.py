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
    parent="fe88b394925f6a6383bbc04633f3720c3db9d7f4"
    first="963841cf049a59b4b208ab028b67be9acb172b0f"
    last="e158f64f01e9f9af4c15c8b72a792746cf7326ae"
    wh="582740a1e1f239d204738310bbd494640f50ebd9ffd6ae2aa987d2aafd1253f0"
    items=[("155",first,parent,"b599e3b5ee2f43bb9ea602a92a01de12fec38a683e002ff0eb23747afd23620c",wh,"a1b55ab17906cb49a8fdbb74c8a0b68c41e953fec5a427cfcb18b6a2b37b43e3"),
           ("155_part2",last,first,"662bb98d28ebe446634a8f88df6b2e8e6848491b5c0f2ef705b29a7b3a4beae0",wh,"3d59e93f417665956b9390372b131a1f2c19dff64810469077f9e5b8a856a775")]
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
            assert digest(get('round155_worker.py'))==worker_hash==j.get('worker_sha256',wh) and j['all_ok']
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round134_worker','round135_worker','round136_worker','research_round126','round155_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import research_round155 as p, round155_worker as w
        import sqlite3, threading, concurrent.futures

        proof=digest(b"audit_proof_0.125")
        def setup(name):
            global a,x,ids,X,Y
            a,ids,X,Y,x,y,_=p._setup_store(root,name,name)
            p._seed_legacy_corrupt(a,ids,X,Y,x,y)
        def repair(v=.125,key=proof,hook=None):
            return w.reconstruct_origin_verified_v155(*a[1:],"S",0,v*x,key,hook=hook)
        def read(db=None):
            return w.retrieve_eligible_top_k(a[3],db or a[1],"S",np.array([1.,1.,0.,0.]))[0]
        def state():
            m=w.VersionedProvisionalMemoryV2.load_state(json.loads(Path(a[4]).read_text()))
            st=w.ImmutableIndexStoreV2.load_checkpoint(a[3])
            return float(m.mem[0][0]),float(st._Y[0,0]),st._version
        (root/"round154_worker.py").write_bytes(get("round154_worker.py"))
        child="""
import os,sys,json,sqlite3,numpy as np
a,proof,case=json.load(sys.stdin)
if case=="legacy":
    import round154_worker as w
    w._clear_pending_ckpt_intent=lambda *args: os._exit(73)
    run=w.reconstruct_origin_verified_v154
else:
    import round155_worker as w
    run=w.reconstruct_origin_verified_v155
    orig=sqlite3.connect
    class Conn(sqlite3.Connection):
        marked=False
        def execute(self,sql,*args,**kw):
            result=super().execute(sql,*args,**kw)
            if "UPDATE origin_reconstructions SET status='done'" in sql:
                self.marked=True
            return result
        def __exit__(self,*args):
            if self.marked and case=="before": os._exit(73)
            result=super().__exit__(*args)
            if self.marked and case=="after": os._exit(73)
            return result
    sqlite3.connect=lambda *args,**kw:orig(*args,factory=Conn,**kw)
def hook(stage):
    if case.startswith("drift") and stage==("after_recon_idx" if case=="drift" else "after_recon_mem"): os._exit(73)
run(*a[1:],"S",0,np.array([.125,0,0,0]),proof,hook=hook)
"""
        z=np.eye(4)[2]
        for case in ("before","after","legacy","drift","drift_mem"):
            setup(case)
            assert subprocess.run([sys.executable,"-B","-c",child],cwd=td,input=json.dumps([a,proof,case]),text=True).returncode==73
            with contextlib.closing(sqlite3.connect(a[1])) as db:
                print(case,state(),db.execute("select status,next_ver from origin_reconstructions left join pending_ckpt_intents on repair_key=op_id").fetchall())
                if case.startswith("drift"):
                    assert db.execute("update origin_reconstructions set origin_json=? where status='pending'",(json.dumps([.875,0.,0.,0.]),)).rowcount==1
                    db.commit()
            write=lambda:w.unified_staged_worker_v155(*a,"S","new",2,1,0,z,.3*z,X,Y,ids)
            for fn in ((write,) if case.startswith("drift") else (repair,repair,write)):
                try: print(fn())
                except ValueError as e: print("blocked",e)
            print(case,"end",state(),p._pending_intent_count(a[1]),p._journal_versions_insertion_order(a[2]))
            if case.startswith("drift"):
                with contextlib.closing(sqlite3.connect(a[2])) as db:
                    for key,ph,j in db.execute("select idempotency_key,payload_hash,record_json from publications where version=3"):
                        print("journal origin",json.loads(j)["verified_origin"],"payload matches checkpoint",w.ImmutableIndexStoreV2.load_checkpoint(a[3])._committed_keys[key][1]==ph)
