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

import time, threading, concurrent.futures
if __name__=='__main__':
    head='f294f2d9f6ee8a54f834e08d96ec0546ba5f8618'
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        commits=git('rev-list','--reverse','2b07077..'+head).decode().split()
        assert len(commits)==5
        print(sys.platform,sys.version,np.__version__)
        for rev in commits:
            files=git('diff','--name-only',rev+'^',rev).decode().splitlines()
            base,=[f[:-15] for f in files if f.endswith('MANIFEST.sha256')]
            name,=[f for f in files if f.startswith('research_round') and f.endswith('.py')]
            j=json.loads(get(base+'results.json'))
            assert j['script_sha256']==digest(get(name))
            worker='round224_worker.py' if rev==head else 'round223_worker.py'
            assert j['worker_sha256']==digest(get(worker))
            for line in get(base+'MANIFEST.sha256').decode().splitlines():
                h,file=line.split()
                assert digest(get(base+file))==h
            print(rev,name,j.get('commit')==git('rev-parse',rev+'^').decode().strip(),j['worker_sha256'],digest(get(base+'results.json')),j.get('all_ok'))
        names=['round222_worker','round221_worker','round220_worker','round219_worker','round218_worker','round217_worker','round216_worker','round215_worker','round161_worker','round214_worker','round213_worker','round212_worker','round211_worker','round210_worker','round209_worker','round208_worker','round207_worker','round206_worker','round205_worker','round204_worker','round203_worker','round202_worker','round201_worker','round200_worker','round199_worker','round198_worker','research_round197_part2','round197_worker','round196_worker','round195_worker','round194_worker','round193_worker','round192_worker','round191_worker','round190_worker','round189_worker','round185_worker','round184_worker','round183_worker','round182_worker','round181_worker','research_round181_part6','round186_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']+['round223_worker','round224_worker','research_round223_phaseA','research_round224_phaseA']
        wanted=''.join(head+':'+n+'.py\n' for n in names).encode()
        blobs=io.BytesIO(subprocess.check_output(['git','-C',sys.argv[1],'cat-file','--batch'],input=wanted))
        for n in names:
            size=int(blobs.readline().split()[2])
            (root/(n+'.py')).write_bytes(blobs.read(size))
            assert blobs.read(1)==b'\n'
        for n in ['round223_worker','round224_worker']:
            assert (root/(n+'.py')).read_bytes()==get(n+'.py')
        sys.path.insert(0,td)
        import round224_worker as w, round223_worker as prev, sqlite3
        from research_round158 import _setup_store
        def sql(path,s):
            with contextlib.closing(sqlite3.connect(path)) as c: return c.execute(s).fetchall()
        def state(a):
            db=dict(sql(a[1],'select key,value from store_meta'))
            md=json.loads(Path(a[3]+'.meta.json').read_text())
            h=digest(Path(a[3]).read_bytes())
            return dict(last_op=db.get('last_op_id'),proposals=sql(a[1],'select prop_id,status from proposals order by prop_id'),ledger=sorted(json.loads(db.get('op_ledger_json','{}'))),db=db['ckpt_version'],side=md['ckpt_version'],journal=sql(a[2],'select version from publications order by version'),charges=sql(a[0],'select count(*) from reservations')[0][0],pending=sql(a[1],'select count(*) from pending_ckpt_intents')[0][0],digest_match=h==md['ckpt_sha256']==db['ckpt_sha256'])
        def setup(sid,winner=2):
            a,ids,X,Y,z,*_=_setup_store(root,sid,sid,origin=0.,n_facts=128)
            def stage(key='p0',fid=winner,v=None):
                return w.unified_staged_worker_v223(*a,'S',key,fid,1,0,z,(.35 if key=='p0' else .4)*z,X,Y,ids,ckpt_version=v,lock_timeout_s=(.15 if sid=='writerB' and v==2 else 10))
            assert stage(v=1)['ok']
            return a,stage
        a,stage=setup('A')
        b,_=setup('B',6)
        q=np.eye(4,dtype=np.float32)[0]
        cache=w.AuthBoundCompactCacheV223()
        act=set(range(64))
        all_ids=set(range(128))
        w.update_eligibility_atomic_v166(a[1],'S',0,1,'eligible','init')
        w.publish_membership_snapshot_v179(a[1],'A','S',1,act,all_ids-act)
        def read(ck=a[3],mv=1,gen=1,pin=None):
            r=cache.query_atomic_coherent_snapshot_v223(ck,a[1],q,'S',7,3,'A',gen,mv,expected_ckpt_sha256=pin)
            print('read',r['reason'],r['inner_store_id'],r['gen'],r['mv'],r['auth_rev'],r['act'],r['dor'],r['revs'])
            return r
        print('clean'); good=read()
        child="""import os,sys,numpy as np
from round223_worker import unified_staged_worker_v223
boundary=sys.argv[1]
ids=np.repeat(np.arange(32),2)
X=np.eye(4)[ids%4]
def hook(name):
    if name==boundary: os._exit(73)
unified_staged_worker_v223(*sys.argv[2:],'S','p1',3,1,0,X[0],.4*X[0],X,2*X,ids,ckpt_version=2,lock_timeout_s=10,hook=hook)
"""
        import os
        for mode in ['wrong_store','wrong_session','wrong_version','missing_tail','bad_file','intact']:
            aa,run=setup(mode)
            assert subprocess.run([sys.executable,'-B','-c',child,'before_ckpt_replace',*aa],cwd=root,timeout=30).returncode==73
            p=Path(aa[3]+'.meta.json')
            md=json.loads(p.read_text())
            if mode.startswith('wrong'):
                md[dict(wrong_store='store_id',wrong_session='session_id',wrong_version='ckpt_version')[mode]]=7 if mode=='wrong_version' else 'other'
                p.write_text(json.dumps(md))
            if mode=='missing_tail':
                with contextlib.closing(sqlite3.connect(aa[2])) as c:
                    c.execute('delete from publications where version=1')
                    c.commit()
            if mode=='bad_file': Path(aa[3]).write_bytes(b'incomplete')
            print(mode,w.recover_and_reconcile_v224(aa[1],aa[3],aa[2]))
        aa,wa=setup('writerA')
        bb,wb=setup('writerB')
        original=os.replace
        entered=threading.Event()
        release=threading.Event()
        def hold(name):
            if name=='before_ckpt_replace':
                entered.set()
                assert release.wait(8)
        ids=np.repeat(np.arange(32),2)
        X=np.eye(4)[ids%4]
        def writerA():
            return w.unified_staged_worker_v223(*aa,'S','p1',3,1,0,X[0],.4*X[0],X,2*X,ids,ckpt_version=2,hook=hold,lock_timeout_s=5)
        def writerB():
            start=time.monotonic()
            try: return wb('p1',3,2)
            finally: print('B elapsed with 150ms budget',time.monotonic()-start)
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            f=pool.submit(writerA)
            assert entered.wait(5)
            g=pool.submit(writerB)
            time.sleep(.6)
            print('B done before A released',g.done())
            release.set()
            for future in [f,g]:
                try:
                    result=future.result()
                    print('publication',result.get('ok'),result.get('reason'),result.get('mutated'))
                except Exception as exc: print(type(exc).__name__)
        print('process os.replace restored',os.replace is original)
        os.replace=original
        print('B state',state(bb))
        print('B retry',wb('p1',3,2).get('idempotent_replay'),state(bb))
