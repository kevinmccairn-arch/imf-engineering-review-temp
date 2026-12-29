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
    rev='530626077c34ae4a24d8688c6eec8d23031202d5'
    print(sys.platform,sys.version,np.__version__)
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        commits=git('rev-list','--reverse','39c44fd..'+rev).decode().split()
        assert len(commits)==5
        for i in range(1,8):
            n='201_'+('phase' if i<4 else 'part')+str(i)
            rev=commits[max(0,i-3)]
            base='runs_v3/research_round'+n+'/'
            j=json.loads(get(base+'results.json'))
            assert j['commit']==git('rev-parse',rev+'^').decode().strip()
            name='research_round'+n+'.py'
            script=get(name)
            assert digest(script)==j['script_sha256']
            if 'worker_sha256' in j: assert digest(get('round201_worker.py'))==j['worker_sha256']
            lines=get(base+'MANIFEST.sha256').decode().splitlines()
            for line in lines:
                h,file=line.split()
                assert digest(get(base+file))==h
            print(n,rev,len(lines),'verified',digest(get(base+'results.json')))
            (root/name).write_bytes(script)
        for name in ['round201_worker','round200_worker','round199_worker','round198_worker','research_round197_part2','round197_worker','round196_worker','round195_worker','round194_worker','round193_worker','round192_worker','round191_worker','round190_worker','round189_worker','round185_worker','round184_worker','round183_worker','round182_worker','round181_worker','research_round181_part6','round186_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        import round201_worker as w, sqlite3, round200_worker as base
        from research_round158 import _setup_store
        from research_round201_part6 import rerank_selective_fp64_v201 as rank
        assert w.msvcrt and not w.fcntl
        # Hold the new lock while a second Windows process attempts it and publishes.
        a,ids,X,Y,*_=_setup_store(root,'live','store-X',origin=0.,n_facts=256)
        z=np.eye(4)[0]
        w.unified_staged_worker_v186(*a,'S','p0',2,1,0,z,.35*z,X,Y,ids)
        ck=Path(a[3])
        lock=Path(str(ck)+'.meta.lock')
        meta=Path(str(ck)+'.meta.json')
        def state():
            db=sqlite3.connect(a[1])
            try: m=dict(db.execute('SELECT key,value FROM store_meta'))
            finally: db.close()
            p=json.loads(meta.read_text())
            print('SQLite,sidecar,sha equality',m['ckpt_version'],p['ckpt_version'],m['ckpt_sha256']==p['ckpt_sha256'])
        code="""import sys,json,numpy as np
from pathlib import Path
import round201_worker as w
a=sys.argv[1:]
try:
    with w._cross_process_file_lock(Path(a[3]+'.meta.lock'),timeout_s=.15):
        print('UNEXPECTED acquired')
except TimeoutError: print('native lock blocked second process')
ids=np.repeat(np.arange(32),2)
X=np.eye(4)[ids%4]
w.unified_staged_worker_v186(*a,'S','p1',3,1,0,X[0],.4*X[0],X,2*X,ids)
print('staged publication completed')
"""
        with w._cross_process_file_lock(lock):
            state()
            print(subprocess.check_output([sys.executable,'-B','-c',code,*a],cwd=root,timeout=25).decode().strip())
            state()
        # Simulate missing sidecar on this temporary initialized store only.
        old=meta.with_suffix('.saved')
        meta.rename(old)
        print('missing sidecar',w.write_sidecar_xproc_v201(ck,{'ckpt_version':1}))
        print('new version only',w.write_sidecar_xproc_v201(ck,{'ckpt_version':3}))
        print('pooled transitions: 90/90,0/10',w.evaluate_frozen_schedule_v201(
            {i:'may_transient' for i in range(100)},[(i,'served_ok' if i<90 else 'transient_refusal_ok') for i in range(100)]))
        print('bool schedule key',w.evaluate_frozen_schedule_v201({True:'must_serve'},[(1,'served_ok')]))
        b=bytearray(32)
        print('overlap 2x24 actual 32',w.unique_touched_bytes_2d_v201([np.frombuffer(b,'u1',24,0),np.frombuffer(b,'u1',24,8)]))
        before=len(base._PATH_LOCKS)
        for i in range(10000): w._get_path_lock(root/str(i))
        print('lock-only path churn, table delta',len(base._PATH_LOCKS)-before)
        rng=np.random.default_rng(201)
        for k in [3,7,10]:
            for n in [0,k-1,k]:
                try: print('sparse',k,n,rank(np.ones((n,1),'f'),np.ones(1,'f'),k=k))
                except Exception as e: print('sparse',k,n,type(e).__name__)
            for trial in range(100):
                s=rng.permutation(np.arange(32,dtype='f'))/32
                s[s==30/32]=31/32
                D=np.stack([s,np.sqrt(1-s*s)],axis=1)
                q=np.array([1,0],dtype='f')
                got,mode=rank(D,q,k=k)
                ref=np.argsort(-s,kind='stable')[:k].tolist()
                if ref!=got:
                    print('unit vectors',k,trial,mode,'expected',ref,'got',got)
                    break
