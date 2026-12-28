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
    prev="ba166d286242131bccc6d81bb2d54ef099dc18da"
    last="381bbc924e5ba0a998cdba282ceb5bc04501ac5c"
    wh="7e3a6efe982bca145f3a069c7e354c9aa6b532667b33f6b06ace989738efb386"
    items=[("160",last,prev,"655b32488bb988add3c6170e95df0f88982fa132248ceb0d11be76bb74eb2e07",wh,"998c4ed1ac307ff210c71fcc3f6a4f3f9c8afc574f459f4e9f5026cd5466fcb8"),
           ("160_part2",last,prev,"debb8c9f925a103a6ee9dc02374e97f21fd133c8f5cb321b76e8e679b998324b",wh,"d5bb1f5cc2aa40e440047bb3fe330d230c25a67ef62cbb81f03d0b07c47a788d")]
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
        for name in ['round160_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import research_round158 as p, round160_worker as w
        import sqlite3, threading, concurrent.futures

        import research_round160 as audit
        for test in (audit.test_item_1_per_event_validation,audit.test_item_3_reader_content_checker,audit.test_item_4_pinned_snapshot_bundle):
            result=test()
            print(test.__name__,result.get("all_ok",result.get("ok")))
            assert result.get("all_ok",result.get("ok"))
        a,ids,X,Y,x,y,z=p._setup_store(root,"controls","controls",origin=0.,n_facts=16)
        z=np.eye(4)[2]
        initial=w.ImmutableIndexStoreV2.load_checkpoint(a[3])._Y.copy()
        snap=str(root/"snap")
        for i in (1,2):
            r=w.unified_staged_worker_v160(*a,"S",f"op{i}",2,i,i-1,z,.3*z,X,Y,ids)
            assert r["decision"]=="accept"
            if i==1:
                manifest=w.capture_pinned_snapshot_v160(a[3],a[1],snap)
        def probe(label,live):
            try:
                out=w.retrieve_pinned_snapshot_v160(snap,"S",z,k=1,live_stg_p=live)
                print(label,"generation",out["generation"],"results",out["results"])
                return any(row["fact_id"]==2 for row in out["results"])
            except (ValueError,sqlite3.Error) as exc:
                print(label,"refused",type(exc).__name__)
                return False
        assert probe("before revocation",a[1])
        with contextlib.closing(sqlite3.connect(a[1])) as db:
            db.execute("INSERT OR REPLACE INTO row_eligibility(session_id,fact_id,eligible,status,reason) VALUES ('S',2,0,'revoked','fixture')")
            db.commit()
        assert not probe("live revoked",a[1])
        other=p._setup_store(root,"foreign","foreign",origin=0.,n_facts=16)[0]
        empty=root/"empty.sqlite"
        sqlite3.connect(empty).close()
        for label,path in (("missing",root/"missing.sqlite"),("empty",empty),("foreign",other[1]),("omitted",None)):
            print(label,"returned revoked fact",probe(label,path))
        mp=Path(snap)/"pin_manifest.json"
        mp.write_text(json.dumps(dict(manifest,ckpt_version=99)))
        probe("manifest generation changed from 1",a[1])
        def replay():
            rebuilt,vs,n=w.verify_and_replay_events_v160(initial,a[2],4)
            print("replay",vs,"fact2",rebuilt[2].tolist(),"expected terminal version 2")
        replay()
        with contextlib.closing(sqlite3.connect(a[2])) as db:
            db.execute("delete from publications where version=2")
            db.commit()
        replay()
