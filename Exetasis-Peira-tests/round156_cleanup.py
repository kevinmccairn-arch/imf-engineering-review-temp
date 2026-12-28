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
    parent="e158f64f01e9f9af4c15c8b72a792746cf7326ae"
    wh="439d9c58e7b77cc797b9cb928220699e1f3f0a6fc5f851f944cdd826396fe3fd"
    items=[]
    for n,last,sh,rh in [
        ("156","21b0430c1e26c743bf4ab4e285a305dd9c41e9ad","ed889ed3578d1578c5f488d402e0d8209275dee66a7d3dcd0e7a5971c01871d6","38c4e38045917a07707f134bedce50783a2781c006d0044c517ac50f704cc9ed"),
        ("156_part2","6f5e77feba4ea5c2d5890d538790ebf257d3ed30","643f835f4e80b92558588cbfe78b765d5ed20a933c93e7c40e6fb261df7f7d76","cb3b3eb799dd8e968b403ff0ff0e7899b2c339ad2c8ab0c3531d03d8a7888da4"),
        ("156_part3","ecdf877af2d9ce983155ed50f9da6472b22f7589","5144ef7f38cf6ec9a99445adb61aef3186036c0ce3b3a3f81e3289e6b95c9bb2","817a091fb2e6b9c265069b4b80c2532931e61df149ebe8a83c993ca1517ac220"),
        ("156_part4","327579bd6ebf22bbba6a1610e87b892108605c07","6efe5aab19af876094a9f62c5ec2eef681d54f191203f0f37c0e84a3894d22af","82a1fa0e1164ebd57a7c83f1c2edbcf55ea57fbbe1a018c44aa6855a451a1993"),
        ("156_part5","bf07128de4c917b2b269dcb1436148efa0cca0ff","e7137514f70eff7fb24bcc76a837e9806c5b720de8c2b29da8d6aa664cd900cc","a8542422ecd25754fd44efdf3f887dff025aba85e2c05b8053d698bdc96d0679")]:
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
            assert digest(get('round156_worker.py'))==worker_hash==j.get('worker_sha256',wh) and j['all_ok']
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round156_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import research_round156 as p, round156_worker as w
        import sqlite3, threading, concurrent.futures

        proof=digest(b"audit_proof_0.125")
        def setup(name):
            global a,x,ids,X,Y
            a,ids,X,Y,x,y,_=p._setup_store(root,name,name)
            p._seed_legacy_corrupt(a,ids,X,Y,x,y)
        def repair(v=.125,key=proof,hook=None):
            return w.reconstruct_origin_verified_v156(*a[1:],"S",0,v*x,key,hook=hook)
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
    import round156_worker as w
    run=w.reconstruct_origin_verified_v156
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
        for case in ("before","after","legacy","drift","drift_mem","legacy_gap","drift_missing"):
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
            write=lambda:w.unified_staged_worker_v156(*a,"S","new",2,1,0,z,.3*z,X,Y,ids)
            for fn in ((write,) if case.startswith("drift") else (repair,repair,write)):
                try: print(fn())
                except ValueError as e: print("blocked",e)
            with contextlib.closing(sqlite3.connect(a[1])) as db: print(case,"end",state(),db.execute('select count(*) from pending_ckpt_intents').fetchone()[0],p._journal_versions_insertion_order(a[2]))
            if case.startswith("drift"):
                with contextlib.closing(sqlite3.connect(a[2])) as db:
                    for key,ph,j in db.execute("select idempotency_key,payload_hash,record_json from publications where version=3"):
                        print("journal origin",json.loads(j)["verified_origin"],"payload matches checkpoint",w.ImmutableIndexStoreV2.load_checkpoint(a[3])._committed_keys[key][1]==ph)
