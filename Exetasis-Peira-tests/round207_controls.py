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
    rev='1f183af52683533953e10d7f0617197b4220188b'
    print(sys.platform,sys.version,np.__version__)
    with tempfile.TemporaryDirectory(dir=Path.cwd()) as td:
        root=Path(td)
        commits=git('rev-list','--reverse','d8629f0..'+rev).decode().split()
        assert len(commits)==2
        for i,suffix in enumerate(['phaseA','phaseB','phaseC']):
            n='207_'+suffix
            rev=commits[[0,1,1][i]]
            base='runs_v3/research_round'+n+'/'
            j=json.loads(get(base+'results.json'))
            assert j['commit']==git('rev-parse',rev+'^').decode().strip()
            name='research_round'+n+'.py'
            script=get(name)
            assert digest(script)==j['script_sha256']
            wh=digest(get('round207_worker.py'))
            assert wh==j['worker_sha256']=='cf111cf30e462fe57611b7d269bcb52824ecfd5471da83566f4e5ed924ba4dca'
            print('worker match',wh==j['worker_sha256'],wh,'declared',j['worker_sha256'])
            lines=get(base+'MANIFEST.sha256').decode().splitlines()
            for line in lines:
                h,file=line.split()
                assert digest(get(base+file))==h
            print(n,rev,len(lines),'manifest and script verified',digest(get(base+'results.json')))
            (root/name).write_bytes(script)
        for name in ['round207_worker','round206_worker','round205_worker','round204_worker','round203_worker','round202_worker','round201_worker','round200_worker','round199_worker','round198_worker','research_round197_part2','round197_worker','round196_worker','round195_worker','round194_worker','round193_worker','round192_worker','round191_worker','round190_worker','round189_worker','round185_worker','round184_worker','round183_worker','round182_worker','round181_worker','research_round181_part6','round186_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        sys.stdout.reconfigure(errors="backslashreplace")
        import round207_worker as w, research_round207_phaseC as c
        from research_round158 import _setup_store
        import sqlite3,time,threading
        cache=w.AuthBoundCompactCacheV207()
        def fixture(sid,fid):
            a,ids,X,Y,z,*_=_setup_store(root,sid,sid,origin=0.,n_facts=256)
            w.unified_staged_worker_v186(*a,'S','p0',fid,1,0,z,.35*z,X,Y,ids)
            ar=w.update_eligibility_atomic_v166(a[1],'S',0,1,'eligible','init')
            w.publish_membership_snapshot_v179(a[1],sid,'S',1,set(range(128)),set(range(128,256)))
            args=(a[3],a[1],a[2],'S',z.astype(np.float32),1,7,3)
            opts=dict(min_auth_rev=ar,expected_store_id=sid,expected_membership_ver=1,expected_gen=1,score_merged=True)
            raw=cache.query_dual_channel_authoritative(*args,**opts)
            clean=cache.query_with_provenance_v207(*args,**opts)
            print('clean',sid,len(raw),clean)
            assert raw[2][0]==fid==clean['comb'][0] and len(raw)==9 and raw[-1]==sid
            return args,opts,raw
        args,opts,ra=fixture('store-A',2)
        from unittest.mock import patch
        base=w.AuthBoundCompactCacheV199.query_dual_channel_authoritative
        for other,fid in [('store-B',2),('store-C',6)]:
            bargs,bopts,raw=fixture(other,fid)
            eight=base(cache,*bargs,**bopts)
            assert len(eight)==8 and eight[2][0]==fid
            with patch.object(w.AuthBoundCompactCacheV199,'query_dual_channel_authoritative',return_value=eight):
                print('base result substitution',other,cache.query_with_provenance_v207(*args,**opts))
            for t in [raw,raw[:8]]:
                print('substitute',other,len(t),cache.query_with_provenance_v207(*args,**opts,inner_fn=lambda *a,**kw:t))
        try:
            fixture('store#1 space % Ω',2)
        except Exception as e:
            print('special path live fixture',repr(e))
        path=root/'absent#Ω space.sqlite'
        try: sqlite3.connect(w.sqlite_ro_uri_v205(path),uri=True).close()
        except sqlite3.OperationalError: print('missing RO refused, exists',path.exists())
        sch=[dict(req_id=i,phase=ph) for i,ph in enumerate(['stable_gen1','transition_1_to_2','stable_gen2'])]
        ok=[dict(req_id=i,status='served') for i in range(3)]
        f=w.validate_accounting_v206
        print('bool ID',f(sch,[ok[0],dict(req_id=True,status='served'),ok[2]]))
        print('extra phase',f(sch+[dict(req_id=3,phase='typo')],ok+[dict(req_id=3,status='refused')]))
        print('NaN',f(sch,[ok[0],dict(req_id=1,status='refused'),ok[2]],min_transition_avail=np.nan))
        ck=root/'probe.npz'
        ck.write_bytes(b'checkpoint')
        print('seed',w.write_sidecar_v207(ck,dict(ckpt_version=1,ckpt_sha256=digest(ck.read_bytes())),allow_create=True))
        target=Path(str(ck)+'.meta.json')
        def unlock_later():
            with target.open('rb'):
                ready.set()
                time.sleep(.16)
        ready=threading.Event()
        th=threading.Thread(target=unlock_later)
        th.start()
        ready.wait()
        t0=time.perf_counter()
        try:
            result=w.write_sidecar_v207(ck,dict(ckpt_version=2,ckpt_sha256=digest(ck.read_bytes())),lock_timeout_s=.05)
        except Exception as e: result=repr(e)
        print('50 ms, actual Windows file held 160ms',round(1000*(time.perf_counter()-t0),2),result)
        th.join()
        print('incorrect digest',w.write_sidecar_v207(ck,dict(ckpt_version=3,ckpt_sha256='0'*64)))
        for n in (11,20,100):
            D=np.ones((n,4),np.float32)
            q=np.ones(4,np.float32)
            print('tie',n,w.argpart_fp64_tiesafe_v206(D,q),w.rerank_selective_fp64_v203(D,q))
        rng=np.random.default_rng(205)
        for i in range(100):
            scores=rng.integers(0,5,size=30).astype(np.float32)
            mat=scores[:,None]
            q=np.ones(1,np.float32)
            ids=w.argpart_fp64_tiesafe_v206(mat,q)
            ref=sorted(range(30),key=lambda j:(-scores[j],j))[:10]
            assert ids==ref==w.rerank_selective_fp64_v203(mat,q)[0]
            if scores.tolist()==[0,4,4,2,3,1,2,3,2,4,2,0,2,1,2,2,3,1,4,3,1,4,0,2,3,4,1,1,1,0]:
                print('mixed tie',scores.tolist(),'phaseC',ids,'oracle',ref,'worker',w.rerank_selective_fp64_v203(mat,q))

        print('100 tie matrices matched')
        print('extra field',cache.query_with_provenance_v207(*args,**opts,inner_fn=lambda *a,**kw:(*ra,'extra')))
        print('after held handle and wrong SHA',target.read_text())
        from concurrent.futures import ThreadPoolExecutor
        # Synchronize at entry to the worker lock, without changing digest or lock behavior.
        from unittest.mock import patch
        original=w.cross_process_and_local_lock_deadline_v206
        waiting=threading.Event()
        @contextlib.contextmanager
        def traced(*a,**kw):
            waiting.set()
            with original(*a,**kw): yield
        old=digest(ck.read_bytes())
        with ThreadPoolExecutor(max_workers=1) as ex, patch.object(w,'cross_process_and_local_lock_deadline_v206',traced):
            with original(ck,deadline=time.monotonic()+3,budget_ms=3000):
                job=ex.submit(w.write_sidecar_v207,ck,dict(ckpt_version=3,ckpt_sha256=old),lock_timeout_s=3)
                assert waiting.wait(2)
                tmp=root/'next.npz'
                tmp.write_bytes(b'next checkpoint')
                os.replace(tmp,ck)
                current=digest(ck.read_bytes())
                w.write_sidecar_atomic_v206(ck,dict(ckpt_version=2,ckpt_sha256=current),deadline=time.monotonic()+3)
                print('writer under lock v2',target.read_text(),'matches',json.loads(target.read_text())['ckpt_sha256']==current)
            print('checkpoint replaced under lock, waiting caller returned',job.result())
        print('current sidecar',target.read_text(),'current checkpoint digest',digest(ck.read_bytes()),'match',json.loads(target.read_text())['ckpt_sha256']==digest(ck.read_bytes()))
