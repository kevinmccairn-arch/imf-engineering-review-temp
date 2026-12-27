"""Run with NumPy and a Git checkout of Exetasis-Peira as first argument."""
import os,sys,tempfile,subprocess,json
from pathlib import Path
import numpy as np
rev="1276e749a9ac3407ef4504f713f8f54088d0b29f"
with tempfile.TemporaryDirectory() as td:
    for f in ['research_round126.py','round134_worker.py','round137_worker.py','round135_worker.py','round136_worker.py','research_round137.py','research_round134_part2.py','research_round124.py','research_round134.py','manifold_v1.py','manifold_v2.py']:
        (Path(td)/f).write_bytes(subprocess.check_output(['git','-C',sys.argv[1],'show',rev+':'+f]))
    sys.path.insert(0,td)
    import research_round134 as r

    import round137_worker as new, round134_worker as old
    import sqlite3
    worker=new.unified_staged_worker_v137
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
    child="""
import numpy as np,os,sys
from round137_worker import unified_staged_worker_v137 as worker
ids=np.repeat(np.random.default_rng(int(sys.argv[1])).permutation(32),2)
X=np.eye(4)[ids%4]
Y=X.copy()
Y[:16]=0
x=np.eye(4)[0]
def stop(name):
    if name=='after_stage_saved': os._exit(73)
worker(*sys.argv[2:],'S','staged',0,1,0,x,.3*x,X[:16],Y[:16],ids[:16],hook=stop)
"""
    for i in range(40):
        a=setup(str(i))
        seed=137700+i
        ids=np.repeat(np.random.default_rng(seed).permutation(32),2)
        X=np.eye(4)[ids%4]
        Y=X.copy()
        Y[:16]=0
        rc=subprocess.run([sys.executable,'-B','-c',child,str(seed),*a],cwd=td,timeout=30).returncode
        assert rc==73
        db=sqlite3.connect(a[1])
        status=db.execute("select status from proposals where prop_id='staged'").fetchone()[0]
        db.close()
        v=np.eye(4)[1]
        balanced=np.repeat(np.arange(32),2)
        T=np.eye(4)[balanced%4]
        assert worker(*a,'S','other',1,1,0,v,.3*v,T,T,balanced)['decision']=='accept'
        def resume(): return worker(*a,'S','staged',0,1,0,x,.3*x,X,Y,ids)
        z=resume()
        again=resume()
        assert z['decision']==again['decision']=='accept' and again['replayed']
        assert abs(again['spent']-1/30)<1e-12
        st=r.ImmutableIndexStoreV2.load_checkpoint(a[3])
        m=r.VersionedProvisionalMemoryV2.load_state(json.loads(Path(a[4]).read_text())).mem
        E=np.diag([.3,.3,0.,0.])
        assert np.array_equal(m,E) and np.array_equal(st._Y,E.astype(np.float32))
        assert st._version==2 and set(st._committed_keys)=={'other','staged'}
        db=sqlite3.connect(a[2])
        rows=db.execute("select idempotency_key,fid,vid,version,payload_hash from publications order by version").fetchall()
        db.close()
        assert len(rows)==2 and all(st._committed_keys[k]==(ver,h) and vid==1 and f==int(k=='other') for k,f,vid,ver,h in rows)
        print(seed,rc,status,z['stages'],[row[0] for row in rows],again['spent'])
