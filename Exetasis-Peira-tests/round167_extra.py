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
    prev="83f5eb5b713e45c0d9af21d30363f3e2e1235991"
    wh="6306cfcc9ecf339594c44f3a64e0b5c930801dd4b43ca512f66cec447b06d5e6"
    items=[]
    for n,last,expected in [
        ("167","e88e356fe857b2790a10af66933fdc769a222502","fde85b3fe3bba157a4d93cfa4918422d0ea77745fb9c35604643e244370b9317"),
        ("167_part2","cfc7ffc906b6260d5c043c62afb6f0f9615ac6e3","83e17ff4da935fa9d42a684a8f72b142bc4a73c147eccbb229d56d2a10ba8471"),
        ("167_part3","9f77df17d198b08ca346d745ec2162237325bb47","7d87712bfd9f1321874bc52396c390bd119c363b55cdf6a25461900f87a0cd98"),
        ("167_part4","e84a1008272d58fba9704853318677df6a60f9fb","77122969c4b29b8b34bdfa83458084918d6d6fa3e3ad2e1776b3bf8240394d14")]:
        items.append((n,last,prev,expected))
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
            assert digest(get('round167_worker.py'))==wh==j.get('worker_sha256',wh) and j['all_ok']
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round167_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import research_round158 as p, round167_worker as w
        import sqlite3, threading, concurrent.futures

        import inspect
        a,ids,X,Y,*_=p._setup_store(root,"auth","auth",origin=0.,n_facts=16)
        z=np.eye(4)[2]
        assert w.unified_staged_worker_v167(*a,"S","v1",2,1,0,z,.3*z,X,Y,ids)["decision"]=="accept"
        def eligibility(flag):
            return w.update_eligibility_atomic_v166(a[1],"S",2,flag,"eligible" if flag else "revoked","test")
        read=w.retrieve_consistent_read_v167
        def probe(label,db):
            try:
                r=read(a[3],str(db),"S",z)
                print(label,"auth",r["auth_rev"],"fact",r["results"][0]["fact_id"])
            except ValueError as exc:
                print(label,"refused",exc)
        print("grant revision",eligibility(1))
        probe("before",a[1])
        lines,start=inspect.getsourcelines(read)
        point=start+next(i for i,l in enumerate(lines) if "blocked: set" in l)
        def interleave(frame,event,arg):
            if frame.f_code is read.__code__ and event=="line" and frame.f_lineno==point:
                print("interleaved revocation",eligibility(0))
            return interleave
        sys.settrace(interleave)
        try:
            probe("during",a[1])
        finally:
            sys.settrace(None)
        probe("after",a[1])
        for label,sql in [("no eligibility","DROP TABLE row_eligibility"),
                          ("no digest","DELETE FROM store_meta WHERE key='ckpt_sha256'"),
                          ("no version","DELETE FROM store_meta WHERE key='ckpt_version'")]:
            path=root/(label+".sqlite")
            with contextlib.closing(sqlite3.connect(a[1])) as src, contextlib.closing(sqlite3.connect(path)) as dst:
                src.backup(dst)
                dst.execute(sql)
                dst.commit()
            probe(label,path)

        path=str(root/"history.sqlite")
        w.init_outbox_db_v167(path,2,4)
        assert w.enqueue_outbox_mutation_v167(path,"A",0,1,z)
        w.drain_outbox_exact_once_v167(path)
        try:
            w.init_outbox_db_v167(path,2,1)
            print("reopen dim 1 accepted",w.enqueue_outbox_mutation_v167(path,"B",0,2,np.array([.7])))
            w.drain_outbox_exact_once_v167(path)
        except ValueError as exc:
            print("reopen refused",exc)
        for d in (1,4):
            try:
                w.verify_and_replay_mixed_ledger_v166(np.zeros((2,d)),path,d)
                print("replay passed dim",d)
            except ValueError as exc:
                print("replay refused dim",d,exc)
        m=np.array([.20,.11,.04]+[-.1]*197)
        for label,c in [("positive quantile",np.quantile(m[m>0],.99)),("full order statistic",max(0,sorted(m,reverse=True)[2]))]:
            print(label,round(c,6),"active losses",int((m>c).sum()),"of",len(m))
