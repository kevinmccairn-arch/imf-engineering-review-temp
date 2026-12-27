"""Run with NumPy and a Git checkout of Exetasis-Peira as first argument."""
import os,sys,tempfile,subprocess,json
from pathlib import Path
import numpy as np
rev="89b22d89f33b55d303c53e3d4deb59d7b612289e"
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
        if all(Path(k).exists() for k in ['wait2','wait3']): os._exit(73)
        time.sleep(.01)
    raise TimeoutError
if cut.startswith('wait'):
    lock=msvcrt.locking
    def check(*a):
        try: return lock(*a)
        except OSError:
            Path(cut).touch()
            raise
    msvcrt.locking=check
else:
    cls,name=(r.PublicationJournal,'record_once') if 'journal' in cut else (r.DecisionStore,'mark_committed')
    original=getattr(cls,name)
    def hook(*a,**kw):
        if cut.startswith('before'): stop()
        result=original(*a,**kw)
        stop()
    setattr(cls,name,hook)
r._worker_v124(*json.loads(sys.argv[2]))
"""
    import time
    for cut in ['before_journal','after_journal','before_mark','after_mark']:
        root=Path(td)/('case_'+cut)
        root.mkdir()
        led,dec,pub,ck,mem=[str(root/f) for f in ('led.db','dec.db','pub.db','idx.npz','mem.json')]
        r._init_ckpt(Path(ck),n_rows=8)
        Path(mem).write_text(json.dumps(r.VersionedProvisionalMemoryV2(np.zeros((8,4))).save_state()))
        bids=np.repeat(np.arange(8),2)
        X=np.eye(4)[bids%4]
        q=[1.,0.,0.,0.]
        def args(v): return [led,dec,pub,ck,mem,'S',f'f{int(v==3)}:v{v if v!=3 else 1}',int(v==3),v if v!=3 else 1,q,X.tolist(),(.8*X).tolist(),bids.tolist(),q]
        def start(mode,v):
            return subprocess.Popen([sys.executable,'-B','-c',child,mode,json.dumps(args(v))],cwd=root,env=dict(os.environ,PYTHONPATH=td))
        a=start(cut,1)
        for _ in range(1000):
            if (root/'ready').exists() or a.poll() is not None: break
            time.sleep(.01)
        assert (root/'ready').exists()
        b=start('wait2',2)
        c=start('wait3',3)
        assert a.wait(20)==73 and b.wait(20)==0 and c.wait(20)==0
        for _ in range(2): r._worker_v124(*args(1))
        late=args(0)
        late[6]='distinct:late'
        assert r._worker_v124(*late)['decision']=='stale_rejected'
        assert not r.DecisionStore(dec,session_id='S').list_pending()
        J=[(item['fid'],item['vid']) for item in r.PublicationJournal(pub,session_id='S').list_records()]
        M=r.VersionedProvisionalMemoryV2.load_state(json.loads(Path(mem).read_text())).mem
        store=r.ImmutableIndexStoreV2.load_checkpoint(ck)
        print(cut,'lock contention observed, journal',J,'memory',M[0,0],'index',store._Y[0,0],'spent',r.RiskBudgetLedger(led,session_id='S').total_spent)
        assert J[0]==(0,1) and sorted(J)==[(0,1),(0,2),(1,1)]
        assert store._version==3 and np.allclose(M,store._Y) and np.allclose(M[:2,0],[.51,.30])
