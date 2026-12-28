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

        import research_round159 as audit
        a,ids,X,Y,x,y,z=p._setup_store(root,"controls","controls")
        initial=w.ImmutableIndexStoreV2.load_checkpoint(a[3])
        snap=str(root/"pin.npz")
        initial.save_checkpoint(snap)
        def pin_read():
            try:
                print("pin read",w.retrieve_eligible_top_k(snap,a[1],"S",x))
            except ValueError as e:
                print("pin refused",str(e).split(":")[0])
        print("sidecar exists",Path(snap+".meta.json").exists())
        pin_read()
        for suffix in ("",".meta.json"):
            Path(snap+suffix).write_bytes(Path(a[3]+suffix).read_bytes())
        pin_read()
        def write(i):
            r=w.unified_staged_worker_v159(*a,"S",f"op{i}",2,i,i-1,z,.3*z,X,Y,ids)
            print("write",i,r["decision"],"orthogonal",w.retrieve_eligible_top_k(a[3],a[1],"S",x+y),"aligned",w.retrieve_eligible_top_k(a[3],a[1],"S",z))
            assert r["decision"]=="accept"
        def check():
            rebuilt,versions,count=audit._replay_from_journal(initial._Y,a[2])
            print("replay",versions,"fact2",rebuilt[2],"live match",audit._compare_live_vs_rebuilt(a,rebuilt))
        write(1)
        pin_read()
        check()
        write(2)
        check()
        with contextlib.closing(sqlite3.connect(a[2])) as db:
            rec=json.loads(db.execute("select record_json from publications where version=1").fetchone()[0])
            print("before edit",rec["committed_value"])
            rec["committed_value"][2]+=.5
            print("after edit",rec["committed_value"])
            db.execute("update publications set record_json=? where version=1",(json.dumps(rec),))
            db.commit()
        check()
        # Simulate a missing value via a shape error on the latest event.
        with contextlib.closing(sqlite3.connect(a[2])) as db:
            rec=json.loads(db.execute("select record_json from publications where version=2").fetchone()[0])
            rec["committed_value"]=[.25]
            db.execute("update publications set record_json=? where version=2",(json.dumps(rec),))
            db.commit()
        check()
