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
    rev='5357a1bd4ebeacfc33f216124dc741dd52f59ff5'
    print(sys.platform,sys.version,np.__version__)
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        commits=git('rev-list','--reverse','5306260..'+rev).decode().split()
        assert len(commits)==3
        for i in range(1,6):
            n='202_'+('phase'+chr(64+i) if i<4 else 'part'+str(i))
            rev=commits[max(0,i-3)]
            base='runs_v3/research_round'+n+'/'
            j=json.loads(get(base+'results.json'))
            assert j['commit']==git('rev-parse',rev+'^').decode().strip()
            name='research_round'+n+'.py'
            script=get(name)
            assert digest(script)==j['script_sha256']
            if 'worker_sha256' in j: assert digest(get('round202_worker.py'))==j['worker_sha256']
            lines=get(base+'MANIFEST.sha256').decode().splitlines()
            for line in lines:
                h,file=line.split()
                assert digest(get(base+file))==h
            print(n,rev,len(lines),'verified',digest(get(base+'results.json')))
            (root/name).write_bytes(script)
        for name in ['round202_worker','round201_worker','round200_worker','round199_worker','round198_worker','research_round197_part2','round197_worker','round196_worker','round195_worker','round194_worker','round193_worker','round192_worker','round191_worker','round190_worker','round189_worker','round185_worker','round184_worker','round183_worker','round182_worker','round181_worker','research_round181_part6','round186_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        import research_round202_phaseA as r, research_round202_phaseB as b, round202_worker as w
        import round200_worker as old, inspect, threading, sqlite3
        from unittest.mock import patch
        print(b.test_8_wrapper_dedup(),b.test_9_weak_lock_reclamation(),b.test_10_ties_and_sparse())
        print('staged',inspect.signature(w.unified_staged_worker_v186))
        print('recovery',inspect.signature(__import__('round186_worker').reconstruct_origin_verified_v186))
        print('unknown',w.evaluate_transition_schedule_v202({'g':['served_ok']*9+['unknown']},['g']))
        print('unlisted',w.evaluate_transition_schedule_v202({'g':['served_ok'],'extra':['disclosure']},['g']))
        # Exercise the original validator with cached real tuples, replacing only post-change auth_rev.
        orig=w.AuthBoundCompactCacheV199.query_dual_channel_authoritative
        seen={}; calls=[]; lock=threading.Lock()
        def injected(*args,**kw):
            key=kw['expected_membership_ver']
            with lock:
                if key not in seen: seen[key]=orig(*args,**kw)
                v=seen[key]
                if key==2 and v[-1] is None:
                    calls.append(1)
                    return v[:4]+(v[4]+1000,)+v[5:]
                return v
        with patch.object(w.AuthBoundCompactCacheV199,'query_dual_channel_authoritative',injected):
            print('metadata control',r.test_7_dynamic_64k(root),'modified',len(calls))
        # Independent sparse / tie controls for large and small inputs.
        rng=np.random.default_rng(202)
        modes={}
        for k in (3,7,10):
            for n in [0,1,k-1,k,k+1,64,65,200]:
                for i in range(50):
                    s=rng.permutation(np.arange(n,dtype='f'))/max(n,1)
                    if i%2 and n>k: s[s>=sorted(s)[-2]]=1
                    if i%5==0: s[:]=1
                    ids,mode=w.rerank_selective_fp64_v202(s[:,None],np.ones(1,'f'),k)
                    assert ids==np.argsort(-s,kind='stable')[:k].tolist()
                    modes[mode]=modes.get(mode,0)+1
        print('ranking parity',modes)
        class Trace(np.ndarray):
            def astype(self,*args,**kw):
                shapes.append(self.shape)
                return super().astype(*args,**kw)
        D=np.arange(1000,dtype='f')[:,None].view(Trace)
        D[-1]=D[-2]
        shapes=[]
        print('conversion trace',w.rerank_selective_fp64_v202(D,np.ones(1,'f'),7),shapes)
        a,ids,X,Y,*_=r._setup_store(root,'test','store-X',origin=0.,n_facts=64)
        w.unified_staged_worker_v202(*a,'S','p0',2,1,0,X[0],.35*X[0],X,Y,ids)
        meta=Path(a[3]+'.meta.json')
        meta.rename(root/'saved')
        print('missing on initialized store',w.write_sidecar_xproc_v201(a[3],{'ckpt_version':0}))
        print('strong registry prior',len(old._PATH_LOCKS))
        for i in range(100):
            w.write_sidecar_xproc_v201(root/str(i),{'ckpt_version':0})
        print('after 100 helper paths strong',len(old._PATH_LOCKS),'weak',w.weak_lock_table_size_v202())
        import research_round202_part4 as u
        for n in ['191_part2','192_part2','193_part2','195_part2','201_phase3']:
            p='runs_v3/research_round'+n+'/results.json'
            (root/p).parent.mkdir(parents=True)
            (root/p).write_bytes(get(p))
        u._git_head=lambda:commits[0]
        with contextlib.redirect_stdout(io.StringIO()): assert u.main()==0
        archived=json.loads(get('runs_v3/research_round202_part4/results.json'))
        assert json.loads((u.OUT_DIR/'results.json').read_text())['datasets']==archived['datasets']
        print('historical audit matches all rows')
