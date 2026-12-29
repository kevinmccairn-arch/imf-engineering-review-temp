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
        import round221_worker as w, sqlite3
        from round214_worker import rerank_cached_norms_v212
        import research_round221_phaseA as phase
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
        # Repeat at nonempty prefixes with the next distinct fact interrupted.
        for gen in (2,5,20):
            aa,run=setup('prior'+str(gen))
            for v in range(2,gen+1):
                assert run('mid'+str(v),v+2,v)['ok']
            program=child.replace('ckpt_version=2,','ckpt_version='+str(gen+1)+',')
            assert subprocess.run([sys.executable,'-B','-c',program,'after_mem_replace',*aa],cwd=root,timeout=30).returncode==73
            with contextlib.closing(sqlite3.connect(aa[2])) as c:
                c.execute('delete from publications where version=?',(gen,))
                c.commit()
            r=w.recover_and_reconcile_v221(aa[1],aa[3],journal_p=aa[2])
            print('lost tail',gen,r,'last operation',rows(aa)[-1][1],'ledger owners',[k for k,v in json.loads(dict(sql(aa[1],'select key,value from store_meta'))['op_ledger_json']).items() if v['ckpt_version']==gen])
            print('value check',__import__('round219_worker').verify_actual_checkpoint_value_v219(aa[1],aa[2],aa[3],'S','p1',3))
        # Same target as fact 2 at v1, while mid2 owns generation 2.
        aa,run=setup('equalprior')
        assert run('mid2',4,2)['ok']
        program=child.replace('ckpt_version=2,','ckpt_version=3,').replace("'p1',3,1,0","'p1',2,2,1").replace('.4*X[0]','.35*X[0]')
        assert subprocess.run([sys.executable,'-B','-c',program,'after_mem_replace',*aa],cwd=root,timeout=30).returncode==73
        with contextlib.closing(sqlite3.connect(aa[2])) as c:
            c.execute('delete from publications where version=2')
            c.commit()
        print('equal target before',state(aa))
        print('equal target recovery',w.recover_and_reconcile_v221(aa[1],aa[3],journal_p=aa[2]))
        print('equal target after',state(aa),'last op',rows(aa)[-1][1],'owners',[k for k,v in json.loads(dict(sql(aa[1],'select key,value from store_meta'))['op_ledger_json']).items() if v['ckpt_version']==2])
        # Sample both fact cases per fixture. Keep per-trial predicate intact and inspect actual checkpoint.
        source=(root/'research_round221_part2_durability.py').read_text(encoding='utf8')
        source=source.replace('get_context("fork")','get_context("spawn")').replace('for seed in range(100):','for seed in range(2):')
        source=source.replace('                    bp += 1; total_passed += 1',"""                    bp += 1; total_passed += 1
                    from round181_worker import VersionedProvisionalMemoryV2
                    memory=VersionedProvisionalMemoryV2.load_state(json.loads(Path(a[4]).read_text())).mem[fid][0]
                    with np.load(a[3]) as data:
                        print('predicate passed',bname,'exit',p.exitcode,'fid',fid,'expected',exp_val[0],'actual',data['Y'][fid,0],'memory',memory,'winner',r_post['comb'][0])""")
        source=source.split('if __name__ ==')[0]+"""if __name__=='__main__':
    print('fixture sample passes',_item8_500_exits()['total_passed'],'of 10')
"""
        (root/'sample221.py').write_text(source,encoding='utf8')
        subprocess.run([sys.executable,'sample221.py'],cwd=root,check=True)
