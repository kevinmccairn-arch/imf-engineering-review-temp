"""Run with NumPy and a Git checkout of Exetasis-Peira as first argument."""
import os,sys,tempfile,subprocess,json
from pathlib import Path
import numpy as np
rev="486acb3d560a21fbedd4356b3963d61ef6f6dde1"
with tempfile.TemporaryDirectory() as td:
    for f in ['research_round132_part2.py','research_round124.py','research_round132.py','manifold_v1.py','manifold_v2.py']:
        (Path(td)/f).write_bytes(subprocess.check_output(['git','-C',sys.argv[1],'show',rev+':'+f]))
    sys.path.insert(0,td)
    import research_round132 as r


    import sqlite3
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
    def worker(a,key='p',fid=0,b=0,t=1,dx=.3,n=32,signals=X,bids=ids,weights=(1/9,2/9,6/9)):
        return r.unified_staged_worker(*a,'S',key,fid,t,b,x,dx*x,X[:2*n],signals[:2*n],bids[:2*n],stage_weights=weights)
    def state(a):
        m=r.VersionedProvisionalMemoryV2.load_state(json.loads(Path(a[4]).read_text())).mem
        st=r.ImmutableIndexStoreV2.load_checkpoint(a[3])
        j=r.PublicationJournal(a[2],session_id='S').list_records()
        print('memory',m[:,0].tolist(),'index',st._Y[:,0].round(4),'version',st._version,'journal',len(j))
    child="""
import sys,os,numpy as np,research_round132 as r
cut=sys.argv[1]
if cut=='memory':
    original=os.replace
    def replace(src,dst):
        original(src,dst)
        if str(dst).endswith('mem.json'): os._exit(73)
    os.replace=replace
else:
    cls,method={'stage':(r._UnifiedStageStore,'put'),'index':(r.ImmutableIndexStoreV2,'save_checkpoint'),'journal':(r.PublicationJournal,'record_once')}[cut]
    original=getattr(cls,method)
    def wrap(*a,**kw):
        original(*a,**kw)
        os._exit(73)
    setattr(cls,method,wrap)
ids=np.repeat(np.arange(32),2)
X=np.eye(4)[ids%4]
x=np.eye(4)[0]
r.unified_staged_worker(*sys.argv[2:],'S','p',0,1,0,x,.3*x,X,X,ids,stage_weights=(1/9,2/9,6/9))
"""
    for cut in ['stage','memory','index','journal']:
        a=setup(cut)
        assert subprocess.run([sys.executable,'-B','-c',child,cut,*a],cwd=td).returncode==73
        for i in range(2):
            try: print(cut,'retry',i+1,worker(a))
            except ValueError as e: print(cut,'retry',i+1,str(e).split(':')[0])
        state(a)
    a=setup('sql')
    assert worker(a,fid=2)['decision']=='accept'
    print('changed fact and delta on same key',worker(a,fid=3,dx=.1))
    state(a)
    for j in (1,2): print('next',worker(a,key=str(j),fid=2,b=j,t=j+1))
    db=sqlite3.connect(a[2])
    for doc,fid,vid,raw in db.execute('select doc_id,fid,vid,record_json from publications order by version'):
        print('doc',doc,'SQL fid',fid,'vid',vid,'JSON fact_id',json.loads(raw)['fact_id'])
    db.close()
    print('future base',worker(setup('future'),b=8,t=9))
    print('repeated revision',worker(setup('same'),b=0,t=0))
    a=setup('late')
    order=np.repeat(np.r_[1:9,0,9:32],2)
    print('late prefix',worker(a,n=8,signals=X*0,bids=order))
    try: print('append low ID',worker(a,n=16,signals=X*0,bids=order))
    except ValueError as e: print('append low ID',str(e).split(':')[0])
    a=setup('weights')
    print('policy first',worker(a,n=8,signals=X*0,weights=(6/9,2/9,1/9)))
    print('policy resumed',worker(a,n=32,signals=X*0))
    db=sqlite3.connect(a[1])
    print('stored looks',db.execute('select stage,alpha_s from stages').fetchall(),'sum',db.execute('select sum(alpha_s) from stages').fetchone()[0])
    db.close()
