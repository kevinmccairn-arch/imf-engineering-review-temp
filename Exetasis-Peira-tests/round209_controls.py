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
    rev='f824cf3919f8d69b73066e5d1b4991379e1c2256'
    print(sys.platform,sys.version,np.__version__)
    with tempfile.TemporaryDirectory(dir=Path.cwd()) as td:
        root=Path(td)
        commits=git('rev-list','--reverse','057f5be..'+rev).decode().split()
        assert len(commits)==3
        for i,suffix in enumerate(['phaseA','phaseB','phaseC']):
            n='209_'+suffix
            rev=commits[[0,1,2][i]]
            base='runs_v3/research_round'+n+'/'
            j=json.loads(get(base+'results.json'))
            assert j['commit']==git('rev-parse',rev+'^').decode().strip()
            name='research_round'+n+'.py'
            script=get(name)
            assert digest(script)==j['script_sha256']
            wh=digest(get('round209_worker.py'))
            assert wh==j['worker_sha256']=='a1d581b3e7e09e7be06aea10c4dbe13d5e85015d282b98d9819e01650c22da11'
            print('worker match',wh==j['worker_sha256'],wh,'declared',j['worker_sha256'])
            lines=get(base+'MANIFEST.sha256').decode().splitlines()
            for line in lines:
                h,file=line.split()
                assert digest(get(base+file))==h
            print(n,rev,len(lines),'manifest and script verified',digest(get(base+'results.json')))
            (root/name).write_bytes(script)
        for name in ['round209_worker','round208_worker','round207_worker','round206_worker','round205_worker','round204_worker','round203_worker','round202_worker','round201_worker','round200_worker','round199_worker','round198_worker','research_round197_part2','round197_worker','round196_worker','round195_worker','round194_worker','round193_worker','round192_worker','round191_worker','round190_worker','round189_worker','round185_worker','round184_worker','round183_worker','round182_worker','round181_worker','research_round181_part6','round186_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        import round209_worker as w, sqlite3
        from research_round158 import _setup_store
        def sql(path,s):
            with contextlib.closing(sqlite3.connect(path)) as c: return c.execute(s).fetchall()
        def state(a):
            db=dict(sql(a[1],'select key,value from store_meta'))
            md=json.loads(Path(a[3]+'.meta.json').read_text())
            h=digest(Path(a[3]).read_bytes())
            return dict(db=db['ckpt_version'],side=md['ckpt_version'],journal=sql(a[2],'select version from publications order by version'),charges=sql(a[0],'select count(*) from reservations')[0][0],pending=sql(a[1],'select count(*) from pending_ckpt_intents')[0][0],digest_match=h==md['ckpt_sha256']==db['ckpt_sha256'])
        def setup(sid,winner=2):
            a,ids,X,Y,z,*_=_setup_store(root,sid,sid,origin=0.,n_facts=128)
            def stage(key='p0',fid=winner,v=None):
                return w.unified_staged_worker_v209(*a,'S',key,fid,1,0,z,(.35 if key=='p0' else .4)*z,X,Y,ids,ckpt_version=v)
            assert stage(v=1)['ok']
            return a,stage
        a,stage=setup('A')
        b,_=setup('B',6)
        q=np.eye(4,dtype=np.float32)[0]
        cache=w.AuthBoundCompactCacheV209()
        act=set(range(64))
        all_ids=set(range(128))
        w.update_eligibility_atomic_v166(a[1],'S',0,1,'eligible','init')
        w.publish_membership_snapshot_v179(a[1],'A','S',1,act,all_ids-act)
        def read(ck=a[3],mv=1,gen=1,pin=None):
            r=cache.query_authoritative_snapshot_v209(ck,a[1],q,'S',7,3,'A',gen,mv,expected_ckpt_sha256=pin)
            print('read',r['reason'],r['inner_store_id'],r['gen'],r['mv'],r['auth_rev'],r['act'],r['dor'],r['revs'])
            return r
        print('clean'); good=read()
        print('foreign pinned');read(b[3],pin=good['ckpt_sha256'])
        print('foreign default');read(b[3])
        print('fractional');read(gen=1.5,mv=1.5)
        print('boolean');read(gen=True,mv=True)
        w.publish_membership_snapshot_v179(a[1],'A','S',2,act-{2},(all_ids-act)|{2})
        print('migration requested 1 then 2');read();read(mv=2)
        w.update_eligibility_atomic_v166(a[1],'S',2,0,'revoked','live')
        print('revoked');read(mv=2)
        for name,r in [('origin',dict(good,inner_store_id='B')),('refusal',dict(good,reason='refused')),('digest',dict(good,ckpt_sha256='x')),('order',dict(good,comb=good['comb'][::-1]))]:
            print('validator',name,w.validate_response_schema_v208(r))
        for v in [1,None,2]:
            aa,run=setup('retry'+str(v))
            res=run(v=v)
            print('identical retry',v,res['ok'],res.get('reason'),state(aa))
        child="""import os,sys,numpy as np
from round209_worker import unified_staged_worker_v209
boundary=sys.argv[1]
ids=np.repeat(np.arange(32),2)
X=np.eye(4)[ids%4]
def hook(name):
    if name==boundary: os._exit(73)
unified_staged_worker_v209(*sys.argv[2:],'S','p1',3,1,0,X[0],.4*X[0],X,2*X,ids,ckpt_version=2,hook=hook)
"""
        for bound in ['after_mem_replace','before_ckpt_replace','before_ckpt_meta','after_idx_save','after_journal']:
            aa,run=setup(bound)
            proc=subprocess.run([sys.executable,'-B','-c',child,bound,*aa],cwd=root,timeout=30)
            print(bound,'exit',proc.returncode)
            assert proc.returncode==73
            for _ in range(2):
                try:
                    res=run('p1',3,2)
                    print(res['ok'],res.get('reason'),state(aa))
                except Exception as e: print(type(e).__name__,str(e))
        # Pause a legitimate read directly before its checkpoint load. Complete a normal write.
        from unittest.mock import patch
        from concurrent.futures import ThreadPoolExecutor
        import threading
        aa,run=setup('concurrent')
        w.update_eligibility_atomic_v166(aa[1],'S',0,1,'eligible','init')
        w.publish_membership_snapshot_v179(aa[1],'concurrent','S',1,act,all_ids-act)
        def fetch(g,h):
            return cache.query_authoritative_snapshot_v209(aa[3],aa[1],q,'S',7,3,'concurrent',g,1,h)
        old=digest(Path(aa[3]).read_bytes())
        baseline=fetch(1,old)
        started,release=threading.Event(),threading.Event()
        original=np.load
        def paused(*a,**kw):
            if threading.current_thread() is not threading.main_thread() and str(a[0])==aa[3]:
                started.set()
                assert release.wait(10)
            return original(*a,**kw)
        with ThreadPoolExecutor(max_workers=1) as ex, patch.object(np,'load',paused):
            job=ex.submit(fetch,1,old)
            assert started.wait(5)
            try: assert run('p1',3,2)['ok']
            finally: release.set()
            overlap=job.result()
        now=fetch(2,digest(Path(aa[3]).read_bytes()))
        for label,item in [('before',baseline),('during',overlap),('after',now)]:
            print(label,item['gen'],item['ckpt_sha256'][:12],item['comb'][:3],item['revs'][:3],item['reason'])
        print('matches either serial response',overlap in (baseline,now))
