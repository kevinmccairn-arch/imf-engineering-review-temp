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
    wh="8dded08fbe5d62fac2c3e0dec7873584e9ea7bfac916df490fb6257c2834e3f1"
    chain=["22473fe37faf8ecf215b35b8c3122b8c899a3b73","1be4119844754d45aff17b8380e3357d7a1e6151","4e3f8c742f40a61480686bee5450498a6681e89c","fafa2320acf26c60fd81a781a17c9991b8c0650c"]
    items=[(name,chain[i],chain[i-1]) for name,i in zip(["177","177_part2","177_part3","177_part4"],[1,1,2,3])]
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

            parent=rev
            assert digest(get('round176_worker.py'))==wh==j.get('worker_sha256',wh) and j['all_ok']
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round176_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import research_round158 as p, round176_worker as w
        import sqlite3, threading, concurrent.futures




        import research_round177_part2 as runner
        runner._git_head=lambda:chain[1] # provenance in the temporary checkout
        print("exact zero-loss 95% upper, n=298,299",1-.05**(1/298),1-.05**(1/299))
        for mode in ('original','wrong_generation','forced_refusal'):
            class Observed(w.AuthBoundCompactCacheV176):
                altered=0
                stale_pool=0
                def query_dual_channel_atomic(self,*args,**kwargs):
                    if mode=='forced_refusal':
                        self._refuse('control')
                        e=np.empty(0,dtype=np.int64)
                        return e,e,e,-1,-1,[],'control'
                    aa,dd,cc,g,ar,rv,reason=super().query_dual_channel_atomic(*args,**kwargs)
                    if reason is None:
                        with lock:
                            # rev 1 active, rev 2 dormant, alternating thereafter
                            Observed.stale_pool += int((2 in args[5]) != bool(ar%2))
                            if mode=='wrong_generation':
                                g+=1000
                                Observed.altered+=1
                    return aa,dd,cc,g,ar,rv,reason
            lock=threading.Lock()
            runner.AuthBoundCompactCacheV176=Observed
            with contextlib.redirect_stdout(io.StringIO()):
                rc=runner.main()
            j=json.loads((runner.OUT_DIR/'results.json').read_text())
            print(mode,'exit',rc,'observed', {k:j[k] for k in ('reader_calls','refusals','cache_hits','cache_rebuilds','mixed_gen_errs','all_ok')},'injected generations',Observed.altered,'pool vs intended auth schedule differences',Observed.stale_pool)
        # Reproduce a reader paused after taking its membership copy during a migration.
        a,ids,X,Y,*_=p._setup_store(root,'migration','demo',origin=0.,n_facts=16)
        z=np.eye(4)[0]
        w.unified_staged_worker_v176(*a,'S','m0',0,1,0,z,.4*z,X,Y,ids)
        ar=w.update_eligibility_atomic_v166(a[1],'S',0,1,'eligible','init')
        cache=w.AuthBoundCompactCacheV176(max_entries=8)
        old=set(range(10))
        def read(pool,floor):
            aa,dd,cc,g,rev,rs,why=cache.query_dual_channel_atomic(a[3],a[1],a[2],'S',z.astype(np.float32),pool,set(range(16))-pool,7,3,min_auth_rev=floor,expected_store_id='demo')
            print('generation',g,'authority',rev,'active',aa.tolist(),'dormant',dd.tolist(),'reason',why)
        read(old,ar)
        new_ar=w.update_eligibility_atomic_v166(a[1],'S',3,0,'toggle','move')
        read(old,ar)
        read(old-{2},new_ar)
