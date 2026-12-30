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
        subprocess.run([sys.executable,'-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,check=True)
        print('60 tests passed')
        import research_round223_phaseA as phase
        phase._git_head=lambda:commits[0]
        try: print('Phase A exit',phase.main())
        except Exception as e: print('Phase A exception',type(e).__name__,str(e).replace(td,'TEMP'))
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
                return w.unified_staged_worker_v223(*a,'S',key,fid,1,0,z,(.35 if key=='p0' else .4)*z,X,Y,ids,ckpt_version=v,lock_timeout_s=10)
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
unified_staged_worker_v223(*sys.argv[2:],'S','p1',3,1,0,X[0],.4*X[0],X,2*X,ids,ckpt_version=2,hook=hook)
"""
        from round161_worker import verify_and_replay_events_v161
        def rows(a):
            return sql(a[2],"select session_id,idempotency_key,doc_id,fid,vid,version,payload_hash,record_json from publications order by rowid")
        a0,serial=setup('serial')
        assert serial('p1',3,2)['ok']
        ref=rows(a0)
        def check_events(a):
            pub=rows(a)
            for row,expect in zip(pub,ref):
                d,e=json.loads(row[-1]),json.loads(expect[-1])
                print('row',row[1],'SQL match',row[:-1]==expect[:-1],'record differences',sorted(k for k in set(d)|set(e) if d.get(k)!=e.get(k)))
            try:
                rebuilt,versions,_=verify_and_replay_events_v161(np.zeros((128,4)),a[2],4,2,json.loads(ref[-1][-1])['event_hash'],'S')
                print('replay',versions,rebuilt[3])
            except Exception as exc: print('replay rejected',type(exc).__name__,str(exc))
            print('journal exact',pub==ref, 'checkpoint matches serial',digest(Path(a[3]).read_bytes())==digest(Path(a0[3]).read_bytes()))
        print('uninterrupted',state(a0),json.loads(dict(sql(a0[1],'select key,value from store_meta'))['op_ledger_json'])['p1'])
        check_events(a0)
        for bound in ['after_mem_replace','before_ckpt_replace','before_ckpt_meta','after_idx_save','after_journal']:
            aa,run=setup(bound)
            w.update_eligibility_atomic_v166(aa[1],'S',0,1,'eligible','init')
            w.publish_membership_snapshot_v179(aa[1],bound,'S',1,act,all_ids-act)
            proc=subprocess.run([sys.executable,'-B','-c',child,bound,*aa],cwd=root,timeout=30)
            print(bound,'exit',proc.returncode)
            assert proc.returncode==73
            print('initial',state(aa))
            print('journal type',Path(aa[2]).read_bytes()[:16])
            jpath=aa[2]
            def inspect_read():
                r=cache.query_atomic_coherent_snapshot_v223(aa[3],aa[1],q,'S',7,3,bound,int(state(aa)['db']),1)
                print('read',r['reason'],r.get('gen'),r.get('comb',[])[:3],r.get('revs',[])[:3],sorted(r))
            inspect_read()
            if bound=='before_ckpt_replace': print('v223 on identical state',prev.recover_and_reconcile_v223(aa[1],aa[3],journal_p=jpath))
            for _ in range(2):
                try: print('helper',w.recover_and_reconcile_v224(aa[1],aa[3],journal_p=jpath),state(aa))
                except Exception as exc: print('helper error',type(exc).__name__,str(exc),state(aa))
            inspect_read()
            for _ in range(2):
                try:
                    res=run('p1',3,2)
                    print('retry',res['ok'],res.get('reason'),res.get('ckpt_version'),res.get('idempotent_replay'),state(aa))
                except Exception as e: print(type(e).__name__,str(e))
            result=cache.query_atomic_coherent_snapshot_v223(aa[3],aa[1],q,'S',7,3,bound,2,1)
            receipt=json.loads(dict(sql(aa[1],'select key,value from store_meta'))['op_ledger_json']).get('p1',{})
            print('p1 receipt',receipt.get('op_sha'))
            print('post-retry read',result['reason'],result.get('comb',[])[:3],result.get('revs',[])[:3])
            check_events(aa)
            rec=json.loads(rows(aa)[-1][-1])
            val=rec['committed_value']
            body={k:v for k,v in rec.items() if k not in ('committed_value','event_hash')}
            print('writer serialization matches serial hash',digest(json.dumps(body,sort_keys=True).encode())==json.loads(ref[-1][-1])['event_hash'])
            print('value digest matches float64',rec['value_sha256']==digest(np.asarray(val,dtype=np.float64).tobytes()),'JSON',rec['value_sha256']==digest(json.dumps(val,separators=(',',':')).encode()))
            print('memory matches serial',json.loads(Path(aa[4]).read_text())==json.loads(Path(a0[4]).read_text()))
            with np.load(aa[3]) as data: print('checkpoint Y[3]',data['Y'][3])
        from unittest.mock import patch
        for boundary in ['after_idx_save','after_journal']:
            aa,run=setup('gap'+boundary)
            sid='gap'+boundary
            w.update_eligibility_atomic_v166(aa[1],'S',0,1,'eligible','init')
            w.publish_membership_snapshot_v179(aa[1],sid,'S',1,act,all_ids-act)
            cache=w.AuthBoundCompactCacheV223()
            delegate=cache.query_coherent_snapshot_v213
            def between(*args,**kwargs):
                assert subprocess.run([sys.executable,'-B','-c',child,boundary,*aa],cwd=root,timeout=30).returncode==73
                print('between locks',boundary,state(aa))
                return delegate(*args,**kwargs)
            def query():
                return cache.query_atomic_coherent_snapshot_v223(aa[3],aa[1],q,'S',7,3,sid,2,1)
            with patch.object(cache,'query_coherent_snapshot_v213',between):
                print('interleaved',query())
            print('repeat',query())
            print('repair',w.recover_and_reconcile_v224(aa[1],aa[3],aa[2]))
            print('after repair',query())
        for key,v in [('revs',[999]*10),('auth_rev',999),('ckpt_sha256','a'*64),('comb',list(reversed(good['comb'])))]:
            print('oracle',key,w.validate_response_oracle_v223(dict(good,**{key:v}),'A',1,1))
        for mode in ['release','timeout']:
            aa,run=setup('held'+mode)
            before=state(aa)
            handle=open(aa[3],'rb')
            if mode=='release':
                timer=threading.Timer(.15,handle.close)
                timer.start()
            try:
                start=time.monotonic()
                result=run('p1',3,2)
                print(mode,round(time.monotonic()-start,3),{k:result.get(k) for k in ('ok','reason','mutated')},'initial',before,'now',state(aa))
            finally:
                handle.close()
            print('after release',w.recover_and_reconcile_v224(aa[1],aa[3],aa[2]))
            print('retry',run('p1',3,2).get('ok'),state(aa))
