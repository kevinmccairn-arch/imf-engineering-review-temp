"""Run with NumPy and a Git checkout of Exetasis-Peira as first argument."""
import os,sys,tempfile,subprocess,json
from pathlib import Path
import numpy as np
rev="2eb4dc5dc0e4c357e106037cc468ccc687833dfd"
with tempfile.TemporaryDirectory() as td:
    for f in ['research_round126.py','round134_worker.py','research_round134_part2.py','research_round124.py','research_round134.py','manifold_v1.py','manifold_v2.py']:
        (Path(td)/f).write_bytes(subprocess.check_output(['git','-C',sys.argv[1],'show',rev+':'+f]))
    sys.path.insert(0,td)
    import research_round134 as r


    import sqlite3
    from round134_worker import unified_staged_worker_v134 as worker
    ids=np.repeat(np.arange(32),2)
    X=np.eye(4)[ids%4]
    x=np.eye(4)[0]
    def setup(name):
        root=Path(td)/name
        root.mkdir()
        paths=[str(root/f) for f in ('led.db','stg.db','pub.db','idx.npz','mem.json')]
        r._init_ckpt(Path(paths[3]),n_rows=4)
        Path(paths[4]).write_text(json.dumps(r.VersionedProvisionalMemoryV2(np.zeros((4,4))).save_state()))
        return paths
    def run(a,key='A',fid=0,b=0,t=1,n=32,y=X,q=x,**kw):
        try:
            print(repr(key),worker(*a,'S',key,fid,t,b,q,.3*x,X[:2*n],y[:2*n],ids[:2*n],**kw))
        except (ValueError,IndexError,AssertionError) as e: print(type(e).__name__,str(e)[:90])
    def state(a):
        m=r.VersionedProvisionalMemoryV2.load_state(json.loads(Path(a[4]).read_text())).mem
        st=r.ImmutableIndexStoreV2.load_checkpoint(a[3])
        db=sqlite3.connect(a[1])
        print('memory',m[:,0].tolist(),'index',st._Y[:,0].round(5),'states',db.execute('select prop_id,status,alpha_j from proposals').fetchall())
        db.close()
    child="""
import sys,os,numpy as np
import round134_worker as w
original=w.UnifiedStateStoreV134.put_stage_atomic
def interrupt(self,*args,**kwargs):
    def trace(sql):
        if sql.startswith('UPDATE proposals SET status=') and 'pending_apply' in sql and self.conn.in_transaction:
            os._exit(73)
    self.conn.set_trace_callback(trace)
    return original(self,*args,**kwargs)
w.UnifiedStateStoreV134.put_stage_atomic=interrupt
ids=np.repeat(np.arange(32),2)
X=np.eye(4)[ids%4]
q=np.eye(4)[0]
w.unified_staged_worker_v134(*sys.argv[1:],'S','A',0,1,0,q,.3*q,X,X,ids)
"""
    for branch in ['retry','supersede']:
        a=setup(branch)
        rc=subprocess.run([sys.executable,'-B','-c',child,*a],cwd=td).returncode
        assert rc==73
        db=sqlite3.connect(a[1])
        assert db.execute('select count(*) from stages').fetchone()==(0,)
        assert db.execute('select status from proposals').fetchone()==('verifying',)
        db.close()
        print(branch,'after in-transaction exit: no stage and no pending intent')
        if branch=='supersede': run(a,'B',t=2)
        run(a)
        run(a)
        state(a)
        db=sqlite3.connect(a[2])
        assert db.execute('select idempotency_key from publications').fetchall()==[('A' if branch=='retry' else 'B',)]
        db.close()
    print('signed changes from .625')
    for sign in [-1,1]:
        for step in [2**-28,2**-25,2**-24,2e-6]:
            a=setup(str(sign)+'_'+str(step))
            worker(*a,'S','base',0,1,0,x,.625*x,X,X,ids)
            result=worker(*a,'S','change',0,2,1,x,(sign*step)*x,X,X if sign>0 else -X,ids)
            m=r.VersionedProvisionalMemoryV2.load_state(json.loads(Path(a[4]).read_text())).mem[0,0]
            val=r.ImmutableIndexStoreV2.load_checkpoint(a[3])._Y[0,0]
            print(sign*step,result['decision'],m,float(val))
            assert result['decision']=='accept' and m==.625+sign*step and val==np.float32(m)
