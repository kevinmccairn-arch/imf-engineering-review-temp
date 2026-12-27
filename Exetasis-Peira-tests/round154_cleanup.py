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
    parent="bbb10e3ec284ae705c613b05ca2d7f3278f3f074"
    first="1ee0f3a7b47eb81dc8b2a17cf6ebaf50fc54d879"
    last="fe88b394925f6a6383bbc04633f3720c3db9d7f4"
    wh="ce2383892cadd0398e1f5576c516001cae24114ed8f400e65908287de3a8f8c1"
    items=[("154",first,parent,"ee1fc004ec8f4cc387ce128cc3e896f31951e77a128958f4389f54c46dbd180b",wh,"46cf3851dda00b493753242b92ae1b391d6b02e270e0a180fde1b00bcaac327e"),
           ("154_part2",last,first,"f09dd4775221c749e63b0705f50f1cac1fdf704b8f9fd458b54aa7d62d69ac04",wh,"92c30be0b96878b93546c9c706e9c21f4128cd7699dc704e5dfcdcfda2e69b7d")]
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
            assert digest(get('round154_worker.py'))==worker_hash==j.get('worker_sha256',wh) and j['all_ok']
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round134_worker','round135_worker','round136_worker','research_round126','round154_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import research_round154 as p, round154_worker as w
        import sqlite3, threading, concurrent.futures

        proof=digest(b"audit_proof_0.125")
        def setup(name):
            global a,x,ids,X,Y
            a,ids,X,Y,x,y,_=p._setup_store(root,name,name)
            p._seed_legacy_corrupt(a,ids,X,Y,x,y)
        def repair(v=.125,key=proof,hook=None):
            return w.reconstruct_origin_verified_v154(*a[1:],"S",0,v*x,key,hook=hook)
        def read(db=None):
            return w.retrieve_eligible_top_k(a[3],db or a[1],"S",np.array([1.,1.,0.,0.]))[0]
        def state():
            m=w.VersionedProvisionalMemoryV2.load_state(json.loads(Path(a[4]).read_text()))
            st=w.ImmutableIndexStoreV2.load_checkpoint(a[3])
            return float(m.mem[0][0]),float(st._Y[0,0]),st._version
        setup("cleanup")
        child="""
import os,sys,json,numpy as np,round154_worker as w
a,proof=json.load(sys.stdin)
w._clear_pending_ckpt_intent=lambda *args: os._exit(73)
w.reconstruct_origin_verified_v154(*a[1:],"S",0,np.array([.125,0,0,0]),proof)
"""
        assert subprocess.run([sys.executable,"-B","-c",child],cwd=td,input=json.dumps([a,proof]),text=True).returncode==73
        def inspect_store():
            with contextlib.closing(sqlite3.connect(a[1])) as db:
                print(state(),db.execute("select status,next_ver from origin_reconstructions join pending_ckpt_intents on repair_key=op_id").fetchall())
        inspect_store()
        z=np.eye(4)[2]
        for fn in (repair,repair,lambda:w.unified_staged_worker_v154(*a,"S","new",2,1,0,z,.3*z,X,Y,ids),read):
            try: print(fn())
            except ValueError as e: print("blocked",e)
        inspect_store()
