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
    prev="381bbc924e5ba0a998cdba282ceb5bc04501ac5c"
    wh="e29a4d2d54fd3bef04c646ace14ee079851a45e4b7e6d870330b895a66c3f57e"
    items=[]
    for n,last,expected in [
        ("161","4ba306ca1f75ae00107b74fe62d8701db435ad48","4189f9f02fb0e5f45ae967b10a75a399a6088a527afa891523f90f16d0f9a09c"),
        ("161_part2","4ba306ca1f75ae00107b74fe62d8701db435ad48","028818f7aa4202106d91a9e8d0e294e306aa82d22d3474ae8ba1780e90b41dac"),
        ("162","d14d68b5ace364d6143c3266675b7cf426b77fce","e5bb4af14c9874b7ee7fc830698b4dded8fce793b714100734f5ff78801b50ef"),
        ("163","f8f5eb7ee5df237c5905662d329184aef5dfab43","7e5b9e12b4b01afee94f55edf7edb77564975a09af7d24cd1e1cbdc3ea396f89"),
        ("164","006f8bbcdcb71df21771ff971e6f5e1118aa10b6","f9d332aee48495432410ef9b82bebeec915771829b635be0813d6f295febe2ca")]:
        items.append((n,last,prev,expected))
        if n!="161":
            prev=last
    print(sys.platform,sys.version,np.__version__,os.getenv('OPENBLAS_NUM_THREADS'))
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        for n,rev,parent,expected in items:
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

            parent=rev
            assert digest(get('round161_worker.py'))==wh==j.get('worker_sha256',wh) and j['all_ok']
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round161_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import research_round158 as p, round161_worker as w
        import sqlite3, threading, concurrent.futures

        import research_round161 as audit
        for test in (audit.test_item_1_terminal_binding_and_truncation,audit.test_item_4_pinned_auth_fail_closed):
            result=test()
            print(test.__name__,result.get("all_ok",result.get("ok")))
            assert result.get("all_ok",result.get("ok"))
        a,ids,X,Y,x,y,z=p._setup_store(root,"controls","controls",origin=0.,n_facts=16)
        z=np.eye(4)[2]
        initial=w.ImmutableIndexStoreV2.load_checkpoint(a[3])._Y.copy()
        snap=str(root/"snap")
        for i in (1,2):
            r=w.unified_staged_worker_v161(*a,"S",f"op{i}",2,i,i-1,z,.3*z,X,Y,ids)
            assert r["decision"]=="accept"
            if i==1:
                manifest=w.capture_pinned_snapshot_v161(a[3],a[1],snap)
        def probe(label,live):
            try:
                out=w.retrieve_pinned_snapshot_v161(snap,"S",z,k=1,live_stg_p=live)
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
        mp.write_text(json.dumps(manifest))
        probe("pin DB supplied as live",str(Path(snap)/"state.sqlite"))
        incomplete=str(root/"incomplete.sqlite")
        with contextlib.closing(sqlite3.connect(a[1])) as live, contextlib.closing(sqlite3.connect(incomplete)) as copy:
            live.backup(copy)
            copy.execute("DROP TABLE row_eligibility")
            copy.commit()
        probe("same store missing eligibility table",incomplete)
        import research_round162 as mix
        for idx,(kind,fid,payload) in enumerate([
            ("accept",0,{"rev":1,"value":[0.3,0,0,0]}),
            ("accept",0,{"rev":1,"value":[0.3]}),
            ("accept",-1,{"rev":1,"value":[0.3,0,0,0]}),
            ("accept",0,{"rev":17,"value":[0.3,0,0,0]}),
            ("unknown",0,{}),
            ("idempotent_replay",0,{"op":"never_seen"})]):
            path=str(root/f"case{idx}.sqlite")
            with contextlib.closing(sqlite3.connect(path)) as db:
                db.execute("CREATE TABLE mixed_events (seq INT PRIMARY KEY, kind TEXT, fid INT, payload_json TEXT, prev_eh TEXT, eh TEXT)")
            try:
                head=mix._append_audit_event(path,1,kind,fid,payload,"GENESIS")
                vals,revs,_=mix._replay_mixed_ledger(np.zeros((2,4)),2,path,1,head)
                print(kind,fid,payload,"returned",vals.tolist(),revs)
            except ValueError as exc:
                print(kind,"refused",str(exc))
        print("10k",mix.run_mixed_replay_10k_scale())
        import research_round163 as soak
        # Temporary archive has no .git. Supply the original parent for provenance only.
        soak._git_head=lambda: items[2][1]
        assert soak.main()==0
