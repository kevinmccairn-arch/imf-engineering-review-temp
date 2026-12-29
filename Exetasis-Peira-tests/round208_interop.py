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
    rev='057f5be48c603a83c3a057a8b36b2c856c0a715f'
    print(sys.platform,sys.version,np.__version__)
    with tempfile.TemporaryDirectory(dir=Path.cwd()) as td:
        root=Path(td)
        commits=git('rev-list','--reverse','1f183af..'+rev).decode().split()
        assert len(commits)==2
        for i,suffix in enumerate(['phaseA','phaseB','phaseC','part4']):
            n='208_'+suffix
            rev=commits[[0,0,0,1][i]]
            base='runs_v3/research_round'+n+'/'
            j=json.loads(get(base+'results.json'))
            assert j['commit']==git('rev-parse',rev+'^').decode().strip()
            name='research_round'+n+'.py'
            script=get(name)
            assert digest(script)==j['script_sha256']
            wh=digest(get('round208_worker.py'))
            assert wh==j['worker_sha256']=='bbb3fef8c5ef17ff991d8a6d3cc581edb671809cc02e2fd38250a4701c7010be'
            print('worker match',wh==j['worker_sha256'],wh,'declared',j['worker_sha256'])
            lines=get(base+'MANIFEST.sha256').decode().splitlines()
            for line in lines:
                h,file=line.split()
                assert digest(get(base+file))==h
            print(n,rev,len(lines),'manifest and script verified',digest(get(base+'results.json')))
            (root/name).write_bytes(script)
        for name in ['round208_worker','round207_worker','round206_worker','round205_worker','round204_worker','round203_worker','round202_worker','round201_worker','round200_worker','round199_worker','round198_worker','research_round197_part2','round197_worker','round196_worker','round195_worker','round194_worker','round193_worker','round192_worker','round191_worker','round190_worker','round189_worker','round185_worker','round184_worker','round183_worker','round182_worker','round181_worker','research_round181_part6','round186_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        import round208_worker as w, round202_worker as v202, threading
        from research_round158 import _setup_store
        from concurrent.futures import ThreadPoolExecutor
        for tag,stage in [('v186',w.unified_staged_worker_v186),('v208',w.unified_staged_worker_v208)]:
            a,ids,X,Y,z,*_=_setup_store(root,tag,tag,origin=0.,n_facts=256)
            w.unified_staged_worker_v186(*a,'S','p0',2,1,0,z,.35*z,X,Y,ids)
            ck=Path(a[3])
            meta=Path(str(ck)+'.meta.json')
            h=digest(ck.read_bytes())
            print(tag,'initial',json.loads(meta.read_text())['ckpt_version'],h)
            entered=threading.Event()
            release=threading.Event()
            def paused(src,dst):
                entered.set()
                assert release.wait(10)
                os.replace(src,dst)
            def stage2():
                r=stage(*a,'S','p1',3,1,0,z,.4*z,X,Y,ids)
                print(tag,'result',r.get('ok') if isinstance(r,dict) else type(r).__name__)
            with ThreadPoolExecutor(max_workers=2) as ex:
                fut=ex.submit(w.write_sidecar_v207,ck,dict(ckpt_version=2,ckpt_sha256=h),lock_timeout_s=5,replace_fn=paused)
                assert entered.wait(5)
                live=ex.submit(stage2)
                try:
                    live.result(timeout=1)
                    before=json.loads(meta.read_text())
                    print(tag,'staged completed while .meta.lock held',before['ckpt_version'],'consistent',before['ckpt_sha256']==digest(ck.read_bytes()))
                except TimeoutError:
                    print(tag,'pending after 1s',not live.done())
                finally:
                    release.set()
                print(tag,'sidecar result',fut.result())
                try: live.result(timeout=5)
                except Exception as e: print(tag,'staged after release',type(e).__name__,str(e))
            after=json.loads(meta.read_text())
            import sqlite3
            with contextlib.closing(sqlite3.connect(a[1])) as con:
                print(tag,'durable version',dict(con.execute('select key,value from store_meta'))['ckpt_version'])
            print(tag,'final',after['ckpt_version'],'consistent',after['ckpt_sha256']==digest(ck.read_bytes()))
