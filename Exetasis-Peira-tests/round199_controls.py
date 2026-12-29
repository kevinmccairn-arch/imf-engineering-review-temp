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
    first='9be586442c88c54dfbddc1a4d57f18ed92c14902'
    final='2155782b10480f59c5b267fd55703d746e2bee9d'
    items=[('199',first,final)]
    print(sys.platform,sys.version,np.__version__,os.getenv('OPENBLAS_NUM_THREADS'))
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        for n,rev,parent in items:
            base=f"runs_v3/research_round{n}/"
            raw=get(base+"results.json")
            j=json.loads(raw)
            name=f"research_round{n}.py"
            script=get(name)
            assert git("rev-parse",rev+"^").decode().strip()==j["commit"]==parent
            print(digest(raw))
            for line in get(base+"MANIFEST.sha256").decode().splitlines():
                h,file=line.split()
                assert digest(get(base+file))==h
            assert digest(script)==j["script_sha256"]
            print(n,"verified parent, manifest, script and result")

            wh=digest(get("round199_worker.py"))
            print("worker",wh,"script",digest(script))
            assert wh==j.get('worker_sha256',wh)
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round199_worker','round198_worker','research_round197_part2','round197_worker','round196_worker','round195_worker','round194_worker','round193_worker','round192_worker','round191_worker','round190_worker','round189_worker','round185_worker','round184_worker','round183_worker','round182_worker','round181_worker','research_round181_part6','round186_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        import research_round199 as r, round199_worker as w
        import sqlite3, mmap, threading
        from unittest.mock import patch
        def race():
            a,ids,X,Y,*_=r._setup_store(root,'race','store-R199',origin=0.0,n_facts=256)
            z=np.eye(4)[0]
            meta=Path(str(a[3])+'.meta.json')
            def snapshot():
                with sqlite3.connect(a[1]) as db:
                    state=dict(db.execute('SELECT key,value FROM store_meta'))
                db.close()
                m=json.loads(meta.read_text())
                return (int(state['ckpt_version']),m['ckpt_version'],state['ckpt_sha256']==m['ckpt_sha256'])
            def pub(i,fn=None):
                return w.publish_gen_with_retry_v199(*a,'S',f'p{i}',2+i,1,0,z,(.35+.05*i)*z,X,Y,ids,ck_p=a[3],replace_fn=fn)
            pub(0)
            ar=r.update_eligibility_atomic_v166(a[1],'S',0,1,'eligible','init')
            w.publish_membership_snapshot_v179(a[1],'store-R199','S',1,set(range(128)),set(range(128,256)))
            print('tuple is (database, sidecar, digest agreement)',snapshot())
            def paused(src,dst):
                print('before outer replace',snapshot())
                ready.set()
                if not done.wait(10): raise TimeoutError('second publication blocked')
                os.replace(src,dst)
            ready,done=threading.Event(),threading.Event()
            with r.ThreadPoolExecutor(max_workers=2) as pool:
                older=pool.submit(pub,1,paused)
                if not ready.wait(10): raise TimeoutError('first writer did not reach replace')
                try:
                    print('newer writer',pool.submit(pub,2).result(timeout=8)['sidecar_retry'],snapshot())
                finally:
                    done.set()
                print('older writer resumes',older.result()['sidecar_retry'],snapshot())
            c=w.AuthBoundCompactCacheV199(max_entries=4)
            ans=c.query_dual_channel_authoritative(a[3],a[1],a[2],'S',z.astype('f'),1,7,3,min_auth_rev=ar,expected_store_id='store-R199',expected_membership_ver=1,expected_gen=3,score_merged=True)
            print('expected gen3 read',ans[3],ans[-1],len(ans[2]))
        race()
        def mem():
            g=mmap.ALLOCATIONGRANULARITY
            f=root/'maps.bin'
            f.write_bytes(bytes(2*g))
            a,b=[np.memmap(f,dtype='u1',mode='r',offset=x,shape=(n,)) for x,n in [(0,512),(g,1024)]]
            for v in [[a,b],[b,a],[a[::2]],[memoryview(a)[::2]]]:
                try: print(w.accounting_report_v199(v))
                except Exception as e: print(type(e).__name__,str(e))
        mem()
        class Fake:
            def __init__(self,**kw):
                self._channel_slice_cache={}
                self.cold='max_bytes' in kw
            def query_dual_channel_authoritative(self,*a,**kw):
                if mode=='refuse': return [],[],np.array([]),-1,-1,-1,[],'generation_mismatch'
                return [],[],np.zeros(10,dtype=int),0 if self.cold else 999,-1,1 if self.cold else 999,[],None
        with patch.object(r,'AuthBoundCompactCacheV199',Fake),patch.object(r,'_build_bound_store',return_value=('','','',1)),patch.object(np,'load',return_value={'D':np.zeros((12,4)),'Q':np.zeros((12,4))}):
            for mode in ['refuse','duplicate with wrong warm metadata']:
                print('timing control',mode,r.test_7_validated_latency(root)['ok'])
