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
    from round217_worker import recover_and_reconcile_v217
    bar.wait(timeout=25)
    queue.put(recover_and_reconcile_v217(stg,ck,journal_p=pub,lock_timeout_s=5))
if __name__ == "__main__":
    rev='2a7c2a3afcad8e626046dfa88ae9fa7a3f9d0204'
    print(sys.platform,sys.version,np.__version__)
    with tempfile.TemporaryDirectory(dir=Path.cwd()) as td:
        root=Path(td)
        commits=git('rev-list','--reverse','30d70dd..'+rev).decode().split()
        assert len(commits)==4
        for rev,n in zip(commits,['217_phaseA','217_part2_lifecycle','217_part3_econ_oracle','217_part4_500_exits']):
            base='runs_v3/research_round'+n+'/'
            j=json.loads(get(base+'results.json'))
            name='research_round'+n+'.py'
            script=get(name)
            wh=digest(get('round'+n[:3]+'_worker.py'))
            assert wh==j['worker_sha256']=='1037702a2d5964e538adb425ef891e22e0ca7b49c66654f7ea1cbc22002ac189'
            assert j['script_sha256']==digest(script)
            for line in get(base+'MANIFEST.sha256').decode().splitlines():
                h,file=line.split()
                assert digest(get(base+file))==h
            print(n,rev,'manifest/script/worker OK',digest(get(base+'results.json')), 'parent',j.get('commit')==git('rev-parse',rev+'^').decode().strip(), 'all_ok',j.get('all_ok'))
            (root/name).write_bytes(script)
        for name in ['round217_worker','round216_worker','round215_worker','round161_worker','round214_worker','round213_worker','round212_worker','round211_worker','round210_worker','round209_worker','round208_worker','round207_worker','round206_worker','round205_worker','round204_worker','round203_worker','round202_worker','round201_worker','round200_worker','round199_worker','round198_worker','research_round197_part2','round197_worker','round196_worker','round195_worker','round194_worker','round193_worker','round192_worker','round191_worker','round190_worker','round189_worker','round185_worker','round184_worker','round183_worker','round182_worker','round181_worker','research_round181_part6','round186_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,check=True)
        import round217_worker as w, sqlite3
        from round214_worker import rerank_cached_norms_v212
        import research_round217_phaseA as phase
        print("60 tests OK")
        phase._git_head=lambda:rev
        assert phase.main()==0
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
                return w.unified_staged_worker_v214(*a,'S',key,fid,1,0,z,(.35 if key=='p0' else .4)*z,X,Y,ids,ckpt_version=v)
            assert stage(v=1)['ok']
            return a,stage
        a,stage=setup('A')
        b,_=setup('B',6)
        q=np.eye(4,dtype=np.float32)[0]
        cache=w.AuthBoundCompactCacheV217()
        act=set(range(64))
        all_ids=set(range(128))
        w.update_eligibility_atomic_v166(a[1],'S',0,1,'eligible','init')
        w.publish_membership_snapshot_v179(a[1],'A','S',1,act,all_ids-act)
        def read(ck=a[3],mv=1,gen=1,pin=None):
            r=cache.query_coherent_snapshot_v217(ck,a[1],q,'S',7,3,'A',gen,mv,expected_ckpt_sha256=pin)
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
            print('validator',name,w.validate_response_schema_v212(r),w.validate_response_schema_v212(r,allow_error=True))
        for v in [1,None,2]:
            aa,run=setup('retry'+str(v))
            res=run(v=v)
            print('identical retry',v,res['ok'],res.get('reason'),state(aa))
        child="""import os,sys,numpy as np
from round214_worker import unified_staged_worker_v214
boundary=sys.argv[1]
ids=np.repeat(np.arange(32),2)
X=np.eye(4)[ids%4]
def hook(name):
    if name==boundary: os._exit(73)
unified_staged_worker_v214(*sys.argv[2:],'S','p1',3,1,0,X[0],.4*X[0],X,2*X,ids,ckpt_version=2,hook=hook)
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
                r=cache.query_coherent_snapshot_v217(aa[3],aa[1],q,'S',7,3,bound,int(state(aa)['db']),1)
                print('read',r['reason'],r.get('gen'),r['comb'][:3],r['revs'][:3])
            inspect_read()
            for _ in range(2):
                try: print('helper',w.recover_and_reconcile_v217(aa[1],aa[3],journal_p=jpath),state(aa))
                except Exception as exc: print('helper error',type(exc).__name__,str(exc),state(aa))
            inspect_read()
            for _ in range(2):
                try:
                    res=run('p1',3,2)
                    print('retry',res['ok'],res.get('reason'),res.get('ckpt_version'),res.get('idempotent_replay'),state(aa))
                except Exception as e: print(type(e).__name__,str(e))
            result=cache.query_coherent_snapshot_v217(aa[3],aa[1],q,'S',7,3,bound,2,1)
            receipt=json.loads(dict(sql(aa[1],'select key,value from store_meta'))['op_ledger_json']).get('p1',{})
            print('p1 receipt',receipt.get('op_sha'))
            print('post-retry read',result['reason'],result['comb'][:3],result['revs'][:3])
            check_events(aa)
            rec=json.loads(rows(aa)[-1][-1])
            val=rec['committed_value']
            body={k:v for k,v in rec.items() if k not in ('committed_value','event_hash')}
            print('writer serialization matches serial hash',digest(json.dumps(body,sort_keys=True).encode())==json.loads(ref[-1][-1])['event_hash'])
            print('value digest matches float64',rec['value_sha256']==digest(np.asarray(val,dtype=np.float64).tobytes()),'JSON',rec['value_sha256']==digest(json.dumps(val,separators=(',',':')).encode()))
            print('memory matches serial',json.loads(Path(aa[4]).read_text())==json.loads(Path(a0[4]).read_text()))
            with np.load(aa[3]) as data: print('checkpoint Y[3]',data['Y'][3])
        # A request with no evidence should not be promoted by restarting.
        aa,run=setup('defer')
        z=np.eye(4)[0]
        ids=np.repeat(np.arange(32),2)
        blank=np.zeros((64,4))
        def attempt():
            return w.unified_staged_worker_v214(*aa,'S','later',2,2,1,z,.40*z,blank,blank,ids,ckpt_version=2)
        print('zero evidence',attempt(),state(aa))
        print('zero evidence recovery',w.recover_and_reconcile_v217(aa[1],aa[3],journal_p=aa[2]),state(aa))
        print('zero evidence retry',attempt(),state(aa))
        with np.load(aa[3]) as data: print('checkpoint Y[2]',data['Y'][2])
        # Pause a legitimate read directly before its checkpoint load. Complete a normal write.
        from unittest.mock import patch
        from concurrent.futures import ThreadPoolExecutor
        import threading
        aa,run=setup('concurrent')
        w.update_eligibility_atomic_v166(aa[1],'S',0,1,'eligible','init')
        w.publish_membership_snapshot_v179(aa[1],'concurrent','S',1,act,all_ids-act)
        def fetch(g,h):
            return cache.query_coherent_snapshot_v217(aa[3],aa[1],q,'S',7,3,'concurrent',g,1,h)
        old=digest(Path(aa[3]).read_bytes())
        baseline=fetch(1,old)
        started,release=threading.Event(),threading.Event()
        original=np.load
        def paused(*a,**kw):
            if threading.current_thread() is not threading.main_thread() and isinstance(a[0],io.BytesIO):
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


        for key in ['missing','empty']:
            with contextlib.closing(sqlite3.connect(a[1])) as c:
                if key=='missing': c.execute("delete from store_meta where key='ckpt_sha256'")
                else: c.execute("insert into store_meta values ('ckpt_sha256','')")
                c.commit()
            print('sqlite digest',key)
            read(mv=2)
        D57=np.zeros((32,384),dtype=np.float32)
        D57[:10,0]=[.9,.8,.7,.7,.6,.5,.4,.3,.2,.1]
        D57[3,1]=1e-8
        Q30=np.zeros((1,384),dtype=np.float32)
        Q30[0,:2]=1
        x_norms = np.linalg.norm(D57.astype(np.float64), axis=1)  # cached ONCE!
        def check(D,q,k):
            scores=D.astype(float)@q.astype(float)
            ref=np.lexsort((np.arange(len(D)),-scores))[:k].tolist()
            ans,mode,n=rerank_cached_norms_v212(D,q,np.linalg.norm(D.astype(float),axis=1),k)
            assert ans==ref,(ans,ref)
            return ans,mode,n
        print('interior pair',check(D57,Q30[0],10))
        rng=np.random.default_rng(212)
        for i in range(1000):
            D=rng.normal(size=(32,384)).astype('f')
            D[:12]=D[0]
            D[3,1]+=1e-7
            check(D,rng.normal(size=384).astype('f'),[3,7,10][i%3])
        print('1000 synthetic ordered comparisons OK')

        import multiprocessing as mp
        def exited(label,boundary):
            aa,run=setup(label)
            proc=subprocess.run([sys.executable,'-B','-c',child,boundary,*aa],cwd=root,timeout=30)
            assert proc.returncode==73
            return aa,run
        aa,run=exited('optional','after_mem_replace')
        print('omitted journal',w.recover_and_reconcile_v217(aa[1],aa[3]),state(aa))
        print('omitted retry',run('p1',3,2),state(aa))
        for duplicate in (False,True):
            aa,run=exited('multi'+str(duplicate),'before_ckpt_meta')
            if duplicate:
                with contextlib.closing(sqlite3.connect(aa[2])) as c:
                    c.execute("INSERT INTO publications(session_id,idempotency_key,doc_id,fid,vid,version,payload_hash,record_json) VALUES ('S','dup','f2',2,1,1,'h','{}')")
                    c.commit()
            print('actual race duplicate',duplicate,'before',state(aa))
            ctx=mp.get_context('spawn')
            bar=ctx.Barrier(8)
            queue=ctx.Queue()
            procs=[ctx.Process(target=recover_child,args=(aa[1],aa[3],aa[2],bar,queue)) for _ in range(8)]
            for proc in procs: proc.start()
            for proc in procs: proc.join(30)
            assert all(proc.exitcode==0 for proc in procs)
            results=[queue.get(timeout=5) for _ in procs]
            print('recovered/noop/duplicate refusal',sum(bool(r.get('recovered')) for r in results),sum(bool(r.get('idempotent_noop')) for r in results),sum(r.get('reason')=='duplicate_journal_version' for r in results),'after',state(aa))
            if not duplicate: check_events(aa)

        for boundary in ('after_idx_save','after_journal'):
            aa,run=exited('damaged'+boundary,boundary)
            with contextlib.closing(sqlite3.connect(aa[2])) as c:
                if boundary=='after_idx_save': c.execute('delete from publications where version=1')
                else: c.execute("update publications set fid=7 where version=2")
                c.commit()
            print('journal control',boundary,w.recover_and_reconcile_v217(aa[1],aa[3],journal_p=aa[2]),state(aa))
            check_events(aa)

        for label,counts in [('zero',(0,0)),('excess',(4,5)),('negative',(-1,-1)),('failed',(4,0))]:
            print('generation counts',label,w.validate_lifecycle_availability_v217(64000,64000,0,0,0,*counts))
        print('all refused',w.validate_lifecycle_availability_v217(64000,0,64000,0,0,4,4))
        aa,run=setup('between')
        w.update_eligibility_atomic_v166(aa[1],'S',0,1,'eligible','init')
        w.publish_membership_snapshot_v179(aa[1],'between','S',1,act,all_ids-act)
        base_read=cache.query_coherent_snapshot_v213
        def interleave(*args,**kwargs):
            assert subprocess.run([sys.executable,'-B','-c',child,'after_idx_save',*aa],cwd=root,timeout=30).returncode==73
            return base_read(*args,**kwargs)
        def request():
            return cache.query_coherent_snapshot_v217(aa[3],aa[1],q,'S',7,3,'between',2,1)
        with patch.object(cache,'query_coherent_snapshot_v213',interleave):
            rr=request()
            print('between checks',rr['reason'],rr.get('gen'),rr['comb'][:3],rr['revs'][:3])
        print('next read',request())
        print('repair',w.recover_and_reconcile_v217(aa[1],aa[3],journal_p=aa[2]))
        print('repaired read',request()['revs'][:3])
        # Sample the supplied Part 4 per-trial test unchanged with spawn and extra observations.
        path=root/'research_round217_part4_500_exits.py'
        source=path.read_text(encoding='utf8').replace('get_context("fork")','get_context("spawn")').replace('n_seeds = 100','n_seeds = 1')
        source=source.replace('        rconn.close()',"""        rconn.close()
        with np.load(ar[3]) as data: serial_y=data['Y'][2].copy()""")
        source=source.replace('                if ok:',"""                with np.load(ck_p) as data: actual_y=data['Y'][2].copy()
                print('fixture',bname,'exit',p.exitcode,'passes',ok,'serial',serial_y,'actual',actual_y,'equal',np.array_equal(serial_y,actual_y))
                if ok:""")
        source=source.replace('    all_ok = (total_passed', '    return 0\n    all_ok = (total_passed')
        (root/'sample217.py').write_text(source,encoding='utf8')
        subprocess.run([sys.executable,'sample217.py'],cwd=root,check=True)
