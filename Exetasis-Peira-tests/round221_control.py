"""Run with NumPy and a Git checkout of Exetasis-Peira as the first argument."""
import contextlib, hashlib, io, json, subprocess, sys, tempfile
from pathlib import Path
import numpy as np

def git(*args):
    return subprocess.check_output(["git","-C",sys.argv[1],*args])

def get(path):
    return git("show",rev+":"+path)

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def recover_child(stg,ck,pub,bar,queue):
    from round221_worker import recover_and_reconcile_v221
    bar.wait(timeout=25)
    queue.put(recover_and_reconcile_v221(stg,ck,journal_p=pub,lock_timeout_s=5))
if __name__ == "__main__":
    rev='d7135d2668f9215a46c89f280fbbb4841770c27a'
    print(sys.platform,sys.version,np.__version__)
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        commits=git('rev-list','--reverse','48f1160..'+rev).decode().split()
        assert len(commits)==3
        for rev,n in zip(commits,['221_phaseA','221_part2_durability','221_part3_final']):
            base='runs_v3/research_round'+n+'/'
            j=json.loads(get(base+'results.json'))
            name='research_round'+n+'.py'
            script=get(name)
            wh=digest(get('round'+n[:3]+'_worker.py'))
            assert wh==j['worker_sha256']=='931d1ad6ff1242147a1e72ed256c3b77bedb9c41cc45c6073030e070e6813ce9'
            assert j['script_sha256']==digest(script)
            for line in get(base+'MANIFEST.sha256').decode().splitlines():
                h,file=line.split()
                assert digest(get(base+file))==h
            print(n,rev,'manifest/script/worker OK',digest(get(base+'results.json')), 'parent',j.get('commit')==git('rev-parse',rev+'^').decode().strip(), 'all_ok',j.get('all_ok'))
            (root/name).write_bytes(script)
        for name in ['round221_worker','round220_worker','round219_worker','round218_worker','round217_worker','round216_worker','round215_worker','round161_worker','round214_worker','round213_worker','round212_worker','round211_worker','round210_worker','round209_worker','round208_worker','round207_worker','round206_worker','round205_worker','round204_worker','round203_worker','round202_worker','round201_worker','round200_worker','round199_worker','round198_worker','research_round197_part2','round197_worker','round196_worker','round195_worker','round194_worker','round193_worker','round192_worker','round191_worker','round190_worker','round189_worker','round185_worker','round184_worker','round183_worker','round182_worker','round181_worker','research_round181_part6','round186_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,check=True)
        import research_round221_part2_durability as bench
        from unittest.mock import patch
        import threading
        # Isolate the disclosure counter. Keep the real writes, use a fast reader double.
        # Only the writer thread returns doc 2 once in each revoked interval.
        update=bench.update_eligibility_atomic_v166
        reader=bench.AuthBoundCompactCacheV221.query_atomic_coherent_snapshot_v221
        local=threading.local()
        injected=[]
        def monitor(*args,**kwargs):
            result=update(*args,**kwargs)
            if args[4]=='revoked':
                local.pending=args[3]
            return result
        def synthetic(self,*a,**kw):
            if not hasattr(local,'base'):
                local.base=reader(self,*a,**kw)
            r=dict(local.base,gen=a[7],mv=a[8],ckpt_sha256=kw['expected_ckpt_sha256'])
            active=[3,0,1,4,5,6,7]
            if getattr(local,'pending',None):
                real=reader(self,*a,**kw)
                assert real['reason'] is None and 2 not in real['comb']
                r=real.copy()
                active=[2]+real['act'][:6]
                injected.append((real['gen'],real['mv'],real['auth_rev']))
                local.pending=None
            r.update(act=active,comb=active+r['dor'],revs=[1]*10)
            return r
        with patch.object(bench,'update_eligibility_atomic_v166',monitor),patch.object(bench.AuthBoundCompactCacheV221,'query_atomic_coherent_snapshot_v221',synthetic):
            stats=bench._item9_10_lifecycle_64k()
            print('synthetic disclosure counter control',injected,stats)
