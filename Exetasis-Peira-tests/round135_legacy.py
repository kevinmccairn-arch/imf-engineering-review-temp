"""Run with NumPy and a Git checkout of Exetasis-Peira as first argument."""
import os,sys,tempfile,subprocess,json
from pathlib import Path
import numpy as np
rev="789ae9f2a36e925d37682708ce87d0d5b9b3cb8c"
with tempfile.TemporaryDirectory() as td:
    for f in ['research_round126.py','round134_worker.py','round135_worker.py','research_round135_part2.py','research_round135.py','research_round134_part2.py','research_round124.py','research_round134.py','manifold_v1.py','manifold_v2.py']:
        (Path(td)/f).write_bytes(subprocess.check_output(['git','-C',sys.argv[1],'show',rev+':'+f]))
    sys.path.insert(0,td)
    import research_round134 as r

    import round135_worker as new, round134_worker as old
    import sqlite3
    worker=new.unified_staged_worker_v135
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

    for label,key,fid in [('negative','bad',-1),('empty','',0)]:
        print(label)
        a=setup(label)
        worker=old.unified_staged_worker_v134
        run(a,key=key,fid=fid)
        state(a)
        worker=new.unified_staged_worker_v135
        run(a,key='independent',fid=1)
        state(a)
        run(a,key='affected',fid=fid%4)
        state(a)
    a=setup('replay')
    Y=X.copy()
    Y[:16]=0
    run(a,y=Y)
    Y[20,0]+=1
    run(a,y=Y)
    state(a)
    a=setup('width')
    try: worker(*a,'S','width',0,1,0,x,np.ones(1)*.3,X,X[:,0:1],ids)
    except Exception as e: print('width mismatch',type(e).__name__,str(e)[:110])
    state(a)
    run(a,key='valid',fid=1)
