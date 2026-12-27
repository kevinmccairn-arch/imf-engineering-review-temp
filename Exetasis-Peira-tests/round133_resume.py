"""Run with NumPy and a Git checkout of Exetasis-Peira as first argument."""
import os,sys,tempfile,subprocess,json
from pathlib import Path
import numpy as np
rev="4e6076cff883fcd8b4bd1190ad9dfd65d32dd06e"
with tempfile.TemporaryDirectory() as td:
    for f in ['round133_worker.py','research_round133_part2.py','research_round124.py','research_round133.py','manifold_v1.py','manifold_v2.py']:
        (Path(td)/f).write_bytes(subprocess.check_output(['git','-C',sys.argv[1],'show',rev+':'+f]))
    sys.path.insert(0,td)
    import research_round133 as r


    import sqlite3
    ids=np.repeat(np.arange(32),2)
    X=np.eye(4)[ids%4]
    x=np.eye(4)[0]
    def setup(name,initial=0.):
        root=Path(td)/name
        root.mkdir()
        paths=[str(root/f) for f in ('led.db','stg.db','pub.db','idx.npz','mem.json')]
        r._init_ckpt(Path(paths[3]),n_rows=4)
        Path(paths[4]).write_text(json.dumps(r.VersionedProvisionalMemoryV2(np.zeros((4,4))).save_state()))
        return paths
    def run(a,key='A',b=0,t=1,dx=.3,n=32,y=X,q=x,sid='S'):
        try:
            print(key,r.unified_staged_worker_v133(*a,sid,key,0,t,b,q,dx*x,X[:2*n],y[:2*n],ids[:2*n]))
        except ValueError as e: print('rejected',str(e)[:70])
    def state(a):
        m=r.VersionedProvisionalMemoryV2.load_state(json.loads(Path(a[4]).read_text())).mem
        st=r.ImmutableIndexStoreV2.load_checkpoint(a[3])
        db=sqlite3.connect(a[2])
        print('memory',m[0,0],'index',float(st._Y[0,0]),'journal',db.execute('select session_id,idempotency_key,fid,vid,version from publications order by version').fetchall())
        db.close()
    Y=X.copy()
    Y[:16]=0
    a=setup('stale')
    run(a,n=8,y=Y)
    run(a,'B',t=2,dx=.5)
    state(a)
    run(a,y=Y)
    state(a)
    run(a,'C',b=2,t=3,dx=.1)
    state(a)
    a=setup('identity')
    run(a)
    for label,kw in [('query',dict(q=np.eye(4)[1])),('consumed evidence',dict(y=-X)),('session',dict(sid='other')),('delta',dict(dx=.300001))]:
        print(label)
        run(a,**kw)
    state(a)
    a=setup('small')
    run(a)
    run(a,'B',b=1,t=2,dx=.000002)
    state(a)
    a=setup('sessions')
    run(a)
    run(a,'B',dx=.5,sid='other')
    state(a)
