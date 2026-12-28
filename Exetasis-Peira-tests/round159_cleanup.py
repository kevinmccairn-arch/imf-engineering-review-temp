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
    prev="09eae44642362d98f3908459aa86df16004f800a"
    mid="cd258f7ebd6ed25c13252871c30b06ae96de1aa4"
    last="ba166d286242131bccc6d81bb2d54ef099dc18da"
    wh="6eeb6e83d0b35bd9fffea31a4973c2921e5d11d9f7ee5ec5f5ce48f8b14f7168"
    items=[
        ("158_part3",mid,prev,"b79228945766fe7fe7ab5dc89363112bb9196e2c9794311de0684b90091d818a","ebdbb6d26bb91ac181ddb4762650b92f66538ef9ba9f3e1ea084e3af37181431","b10f6ec4376f43eaf1a1182783420495dacb93755866a4bf2ff720c68d45f404"),
        ("159",last,mid,"704e757b85052d0bcb521dcb3f3ee38bf5674cde63852c174f93457871920adc",wh,"6946147559cea77fa689f618711832092b6117fe74aafc847c233f02b23e7922"),
        ("159_part2",last,mid,"56465ce73270fae8d52eea0270edd7bbd8b8861c6fa871b8785a7dea551ee740",wh,"e11ea9a01cd73a5709e34392b2d5edec4fc7347af5f2e6700bf2c1bbe67c1d4f")]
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
            assert digest(get('round'+n[:3]+'_worker.py'))==worker_hash==j.get('worker_sha256',wh) and j['all_ok']
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round159_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import research_round158 as p, round159_worker as w
        import sqlite3, threading, concurrent.futures

        proof=digest(b"audit_proof_0.125")
        def setup(name):
            global a,x,ids,X,Y
            a,ids,X,Y,x,y,_=p._setup_store(root,name,name)
            p._seed_legacy_corrupt(a,ids,X,Y,x,y)
        def repair(v=.125,key=proof,hook=None):
            return w.reconstruct_origin_verified_v159(*a[1:],"S",0,v*x,key,hook=hook)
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
if case.startswith("legacy"):
    import round154_worker as w
    w._clear_pending_ckpt_intent=lambda *args: os._exit(73)
    run=w.reconstruct_origin_verified_v154
else:
    import round159_worker as w
    run=w.reconstruct_origin_verified_v159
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
        for case in ("before","after","legacy","drift","drift_mem","legacy_gap","drift_missing","legacy_middle","legacy_column","legacy_origin","legacy_fid","legacy_session","legacy_extra"):
            setup(case)
            assert subprocess.run([sys.executable,"-B","-c",child],cwd=td,input=json.dumps([a,proof,case]),text=True).returncode==73
            with contextlib.closing(sqlite3.connect(a[1])) as db:
                print(case,state(),db.execute("select status,next_ver from origin_reconstructions left join pending_ckpt_intents on repair_key=op_id").fetchall())
                if case.startswith("drift"):
                    assert db.execute("update origin_reconstructions set origin_json=? where status='pending'",(json.dumps([.875,0.,0.,0.]),)).rowcount==1
                    db.commit()
            if case=="legacy_gap":
                with contextlib.closing(sqlite3.connect(a[2])) as db:
                    assert db.execute("delete from publications where version=3").rowcount==1
                    db.commit()
            if case=="drift_missing":
                with contextlib.closing(sqlite3.connect(a[1])) as db:
                    assert db.execute("delete from store_meta where key like 'recon_rph:%'").rowcount==1
                    db.commit()
            if case in ("legacy_middle","legacy_origin","legacy_column"):
                with contextlib.closing(sqlite3.connect(a[2])) as db:
                    if case=="legacy_middle":
                        assert db.execute("delete from publications where version=2").rowcount==1
                    elif case=="legacy_column":
                        assert db.execute("update publications set version=99 where version=3").rowcount==1
                    else:
                        rec=json.loads(db.execute("select record_json from publications where version=3").fetchone()[0])
                        assert rec["verified_origin"][0]==.125
                        rec["verified_origin"][0]=.875
                        db.execute("update publications set record_json=? where version=3",(json.dumps(rec),))
                    db.commit()
            if case in ("legacy_fid","legacy_session","legacy_extra"):
                with contextlib.closing(sqlite3.connect(a[2])) as db:
                    if case=="legacy_fid":
                        db.execute("update publications set fid=2 where version=3")
                    elif case=="legacy_session":
                        rec=json.loads(db.execute("select record_json from publications where version=3").fetchone()[0])
                        rec["session_id"]="other"
                        db.execute("update publications set record_json=? where version=3",(json.dumps(rec),))
                    else:
                        rec=json.loads(db.execute("select record_json from publications where version=2").fetchone()[0])
                        rec.update(ver=4,prop_id="unexpected")
                        db.execute("insert into publications select session_id,'unexpected',doc_id,fid,vid,4,payload_hash,? from publications where version=2",(json.dumps(rec),))
                    db.commit()
            write=lambda:w.unified_staged_worker_v159(*a,"S","new",2,1,0,z,.3*z,X,Y,ids)
            for fn in ((write,) if case.startswith("drift") else (repair,repair,write)):
                try: print(fn())
                except ValueError as e: print("blocked",e)
            with contextlib.closing(sqlite3.connect(a[1])) as db: print(case,"end",state(),db.execute('select count(*) from pending_ckpt_intents').fetchone()[0],p._journal_versions_insertion_order(a[2]))
            if case.startswith("drift"):
                with contextlib.closing(sqlite3.connect(a[2])) as db:
                    for key,ph,j in db.execute("select idempotency_key,payload_hash,record_json from publications where version=3"):
                        print("journal origin",json.loads(j)["verified_origin"],"payload matches checkpoint",w.ImmutableIndexStoreV2.load_checkpoint(a[3])._committed_keys[key][1]==ph)
            if case.startswith("legacy"):
                with contextlib.closing(sqlite3.connect(a[2])) as db:
                    print("journal",[(v,f,json.loads(j).get("session_id")) for v,f,j in db.execute("select version,fid,record_json from publications order by rowid")])
