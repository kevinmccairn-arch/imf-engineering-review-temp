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
    from round222_worker import recover_and_reconcile_v222
    bar.wait(timeout=25)
    queue.put(recover_and_reconcile_v222(stg,ck,journal_p=pub,lock_timeout_s=5))
if __name__ == "__main__":
    rev='2b070774276fa0f8f353346da76b779be64cc449'
    print(sys.platform,sys.version,np.__version__)
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        commits=git('rev-list','--reverse','d7135d2..'+rev).decode().split()
        assert len(commits)==19
        for rev in commits[:3]:
            files=git('diff','--name-only',rev+'^',rev).decode().splitlines()
            base,=[f[:-15] for f in files if f.endswith('MANIFEST.sha256')]
            name,=[f for f in files if f.startswith('research_round222') and f.endswith('.py')]
            j=json.loads(get(base+'results.json'))
            script=get(name)
            assert digest(get('round222_worker.py'))==j['worker_sha256']=='5abe71efd023287eec09ff968ed810adfb0841807e4de374828637fbfd398b4a'
            assert j['script_sha256']==digest(script)
            for line in get(base+'MANIFEST.sha256').decode().splitlines():
                h,file=line.split()
                assert digest(get(base+file))==h
            print(name,rev,'manifest/script/worker OK',digest(get(base+'results.json')), 'parent',j.get('commit')==git('rev-parse',rev+'^').decode().strip(), 'all_ok',j.get('all_ok'))
            (root/name).write_bytes(script)
        rev=commits[-1]
        for name in ['round222_worker','round221_worker','round220_worker','round219_worker','round218_worker','round217_worker','round216_worker','round215_worker','round161_worker','round214_worker','round213_worker','round212_worker','round211_worker','round210_worker','round209_worker','round208_worker','round207_worker','round206_worker','round205_worker','round204_worker','round203_worker','round202_worker','round201_worker','round200_worker','round199_worker','round198_worker','research_round197_part2','round197_worker','round196_worker','round195_worker','round194_worker','round193_worker','round192_worker','round191_worker','round190_worker','round189_worker','round185_worker','round184_worker','round183_worker','round182_worker','round181_worker','research_round181_part6','round186_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,check=True)
        import round222_worker as w, sqlite3
        from round214_worker import rerank_cached_norms_v212
        import research_round222_phaseA as phase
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
                return w.unified_staged_worker_v214(*a,'S',key,fid,1,0,z,(.35 if key=='p0' else .4)*z,X,Y,ids,ckpt_version=v,lock_timeout_s=10)
            assert stage(v=1)['ok']
            return a,stage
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
        import multiprocessing as mp
        def exited(label,boundary):
            aa,run=setup(label)
            proc=subprocess.run([sys.executable,'-B','-c',child,boundary,*aa],cwd=root,timeout=30)
            assert proc.returncode==73
            return aa,run
        # Second abrupt exit inside recovery, preserving worker source bytes.
        kill_recovery="""import sys,os,round222_worker as w
hook,st,ck,pub=sys.argv[1:]
f=getattr(w,hook)
def crash(*a,**kw):
    f(*a,**kw)
    os._exit(74)
setattr(w,hook,crash)
w.recover_and_reconcile_v222(st,ck,journal_p=pub)
"""
        for i,hook in enumerate(['_write_canonical_journal_row','write_sidecar_atomic_v206']):
            aa,run=exited('twice'+str(i),'before_ckpt_meta')
            rc=subprocess.run([sys.executable,'-B','-c',kill_recovery,hook,aa[1],aa[3],aa[2]],cwd=root,timeout=30).returncode
            assert rc==74
            print('recovery exit',hook,rc,state(aa))
            for _ in range(2):
                print('restart',w.recover_and_reconcile_v222(aa[1],aa[3],journal_p=aa[2]))
            print('second crash parity',rows(aa)==ref,json.loads(Path(aa[4]).read_text())==json.loads(Path(a0[4]).read_text()),state(aa))
            check_events(aa)
        # Vary global generation while publishing a fresh fact at revision 1.
        for gen in (5,20,100):
            aa,run=setup('deep'+str(gen))
            for v in range(2,gen):
                try: res=run('mid'+str(v),v+2,v)
                except PermissionError as exc:
                    print('setup interrupted',gen,v,exc.winerror)
                    res={'ok':False,'reason':'PermissionError'}
                if not res['ok']: break
            if not res['ok']:
                print('setup incomplete',gen,v,res.get('reason'))
                continue
            program=child.replace('ckpt_version=2,','ckpt_version='+str(gen)+',')
            rc=subprocess.run([sys.executable,'-B','-c',program,'after_idx_save',*aa],cwd=root,timeout=30).returncode
            r=w.recover_and_reconcile_v222(aa[1],aa[3],journal_p=aa[2])
            versions=[row[5] for row in rows(aa)]
            retry=run('p1',3,gen)
            print('generation',gen,'exit',rc,'helper',r,'versions exact',versions==list(range(1,gen+1)),'journal tail',versions[-1],'retry',retry.get('ok'),retry.get('reason'),retry.get('idempotent_replay'))
