"""Run with NumPy and a Git checkout of Exetasis-Peira as first argument."""
import os,sys,tempfile,subprocess,json
from pathlib import Path
import numpy as np
rev="fcf20bcf9fea4f563c80347d6d06414032eb6cf8"
with tempfile.TemporaryDirectory() as td:
    for f in ['research_round128_part2.py','research_round126.py','research_round126_part2.py','research_round124.py','manifold_v1.py','manifold_v2.py']:
        (Path(td)/f).write_bytes(subprocess.check_output(['git','-C',sys.argv[1],'show',rev+':'+f]))
    sys.path.insert(0,td)
    import research_round124 as r

    child = """
import os,sys,json,time,msvcrt
from pathlib import Path
import research_round124 as r
cut=sys.argv[1]
def stop():
    Path('ready').touch()
    for _ in range(1000):
        if Path('waiting').exists(): os._exit(73)
        time.sleep(.01)
    raise TimeoutError
if cut=='waiter':
    lock=msvcrt.locking
    def check(*a):
        try: return lock(*a)
        except OSError:
            Path('waiting').touch()
            raise
    msvcrt.locking=check
else:
    connect=r.DecisionStore._connect
    class Proxy:
        def __init__(self,obj): self.obj=obj
        def __getattr__(self,k): return getattr(self.obj,k)
        def execute(self,sql,*a):
            hit=sql=='COMMIT' and sys._getframe(1).f_code.co_name=='_put_decision_and_iv_tx'
            if hit and cut=='before': stop()
            out=self.obj.execute(sql,*a)
            if hit and cut=='after': stop()
            return out
    r.DecisionStore._connect=lambda self:Proxy(connect(self))
    replace=os.replace
    def swap(src,dst):
        replace(src,dst)
        if Path(dst).name==cut: stop()
    os.replace=swap
r._worker_v124(*json.loads(sys.argv[2]))
"""
    import time
    for cut in ['before','after','mem.json','idx.npz']:
        root=Path(td)/('case_'+cut)
        root.mkdir()
        led,dec,pub,ck,mem=[str(root/f) for f in ('led.db','dec.db','pub.db','idx.npz','mem.json')]
        r._init_ckpt(Path(ck),n_rows=8)
        Path(mem).write_text(json.dumps(r.VersionedProvisionalMemoryV2(np.zeros((8,4))).save_state()))
        bids=np.repeat(np.arange(8),2)
        X=np.eye(4)[bids%4]
        q=[1.,0.,0.,0.]
        def args(v): return [led,dec,pub,ck,mem,'S',f'f0:v{v}',0,v,q,X.tolist(),(.8*X).tolist(),bids.tolist(),q]
        def start(mode,v):
            return subprocess.Popen([sys.executable,'-B','-c',child,mode,json.dumps(args(v))],cwd=root,env=dict(os.environ,PYTHONPATH=td))
        a=start(cut,1)
        for _ in range(1000):
            if (root/'ready').exists() or a.poll() is not None: break
            time.sleep(.01)
        assert (root/'ready').exists()
        b=start('waiter',2)
        assert a.wait(20)==73 and b.wait(20)==0
        for _ in range(2): r._worker_v124(*args(1))
        J=[item['vid'] for item in r.PublicationJournal(pub,session_id='S').list_records()]
        M=r.VersionedProvisionalMemoryV2.load_state(json.loads(Path(mem).read_text())).mem
        store=r.ImmutableIndexStoreV2.load_checkpoint(ck)
        print(cut,'lock contention observed, journal',J,'memory',M[0,0],'index',store._Y[0,0],'spent',r.RiskBudgetLedger(led,session_id='S').total_spent)
        assert J==([2] if cut=='before' else [1,2])
        assert store._version==len(J) and np.allclose(M,store._Y) and np.isclose(M[0,0],.3 if cut=='before' else .51)
