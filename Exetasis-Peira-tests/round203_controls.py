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
    rev='2cc95a87584c4bcf265888ec21dbd6aa6cfe3878'
    print(sys.platform,sys.version,np.__version__)
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        commits=git('rev-list','--reverse','5357a1b..'+rev).decode().split()
        assert len(commits)==2
        for i in range(1,5):
            n='203_'+('phase'+chr(64+i) if i<4 else 'part'+str(i))
            rev=commits[max(0,i-3)]
            base='runs_v3/research_round'+n+'/'
            j=json.loads(get(base+'results.json'))
            assert j['commit']==git('rev-parse',rev+'^').decode().strip()
            name='research_round'+n+'.py'
            script=get(name)
            assert digest(script)==j['script_sha256']
            wh=digest(get('round203_worker.py'))
            print('worker match',wh==j['worker_sha256'],wh,'declared',j['worker_sha256'])
            lines=get(base+'MANIFEST.sha256').decode().splitlines()
            for line in lines:
                h,file=line.split()
                assert digest(get(base+file))==h
            print(n,rev,len(lines),'manifest and script verified',digest(get(base+'results.json')))
            (root/name).write_bytes(script)
        for name in ['round203_worker','round202_worker','round201_worker','round200_worker','round199_worker','round198_worker','research_round197_part2','round197_worker','round196_worker','round195_worker','round194_worker','round193_worker','round192_worker','round191_worker','round190_worker','round189_worker','round185_worker','round184_worker','round183_worker','round182_worker','round181_worker','research_round181_part6','round186_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        import research_round203_phaseA as r, research_round203_phaseB as b, round203_worker as w
        import threading,time
        from unittest.mock import patch
        # Repeat A's validator with genuine tuples from B. B stays at mv1.
        cls=w.AuthBoundCompactCacheV199
        orig=cls.query_dual_channel_authoritative
        saved={}
        counts=[0,0]
        lock=threading.Lock()
        def substitute(*args,**kw):
            if kw['expected_store_id']=='store-203B':
                first=orig(*args,**kw)
                saved[first[4]]=first
                new_ar=w.update_eligibility_atomic_v166(args[2],'S',2,0,'revoked','control-B')
                second=orig(*args,**dict(kw,min_auth_rev=new_ar))
                assert second[-1] is None and second[4]==new_ar and second[5]==1
                saved[new_ar]=second
                return first
            if not saved: return orig(*args,**kw)
            result=saved[kw['min_auth_rev']]
            with lock:
                counts[0]+=1
                counts[1]+=int(result[5]!=kw['expected_membership_ver'])
            return result
        with patch.object(cls,'query_dual_channel_authoritative',substitute):
            print('validator control with real cached B tuples',r.test_1_to_4_independent_ar_64k(root))
        print('B for A',counts[0],'including wrong requested membership',counts[1])
        for tt in [{'t':['served_ok']*9+['unknown']},{'t':['served_ok'],'extra':['disclosure']}]:
            print('transition',w.evaluate_transition_schedule_v202(tt,['t']))
        a,ids,X,Y,*_=r._setup_store(root,'init','store-X',origin=0.,n_facts=32)
        w.unified_staged_worker_v202(*a,'S','p0',2,1,0,X[0],.35*X[0],X,Y,ids)
        meta=Path(a[3]+'.meta.json')
        print('before removing temporary fixture metadata',json.loads(meta.read_text())['ckpt_version'])
        meta.rename(root/'original')
        print('missing initialized sidecar',w.write_sidecar_xproc_v203(a[3],{'ckpt_version':0}))
        def timeout():
            ck=root/'timeout'
            box=w._get_path_lock_v202(ck)
            box.lock.acquire()
            timer=threading.Timer(.25,box.lock.release)
            timer.start()
            t=time.monotonic()
            result=w.write_sidecar_xproc_v203(ck,{'ckpt_version':1},lock_timeout_s=.05)
            print('50ms deadline, local lock held 250ms',round(time.monotonic()-t,3),result)
            timer.join()
        timeout()
        print(b.test_8_unified_lock_lifetime(root))
        print(b.test_11_global_id_ties_sparse())
        class Trace(np.ndarray):
            def astype(self,*args,**kw):
                shapes.append(self.shape)
                return super().astype(*args,**kw)
        D=np.arange(1000,dtype='f')[:,None].view(Trace)
        D[-1]=D[-2]
        shapes=[]
        print('conversion trace',w.rerank_selective_fp64_v203(D,np.ones(1,'f'),7),shapes)
        for mask in [[0,1],[0,2],[0,-1],[0,float('nan')]]:
            print('eligibility',mask,w.rerank_selective_fp64_eligible_v203(np.ones((2,1),'f'),np.ones(1,'f'),mask,[10,20],1))
        print('identical IDs',w.rerank_selective_fp64_eligible_v203(np.ones((2,1),'f'),np.ones(1,'f'),[1,1],[10,10],2))
