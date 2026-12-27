"""Run with NumPy and a Git checkout of Exetasis-Peira as first argument."""
import os,sys,tempfile,subprocess,json
from pathlib import Path
import numpy as np
rev="5b25de4a24ae85a987538ca71e11e7665cba8fe8"
with tempfile.TemporaryDirectory() as td:
    for f in ['research_round126.py','round134_worker.py','round140_worker.py','round135_worker.py','round136_worker.py','research_round140.py','research_round134_part2.py','research_round124.py','research_round134.py','manifold_v1.py','manifold_v2.py']:
        (Path(td)/f).write_bytes(subprocess.check_output(['git','-C',sys.argv[1],'show',rev+':'+f]))
    sys.path.insert(0,td)
    import research_round134 as r

    import round140_worker as new, round134_worker as old
    import sqlite3
    worker=new.unified_staged_worker_v140
    ids=np.repeat(np.arange(32),2)
    X=np.eye(4)[ids%4]
    x=np.eye(4)[0]
    def setup(name,origin):
        root=Path(td)/name
        root.mkdir()
        paths=[str(root/f) for f in ('led.db','stg.db','pub.db','idx.npz','mem.json')]
        from research_round124 import RollingIndexMigrator
        mig=RollingIndexMigrator()
        mig.mu_nat,mig.sd_nat,mig.mu_mig,mig.sd_mig=0.,1.,0.,1.
        Z=np.zeros((4,4))
        Z[0,0]=origin
        Y=Z.astype(np.float32)
        r.ImmutableIndexStoreV2(mig,Y,Y.copy(),np.zeros(4,dtype=bool)).save_checkpoint(paths[3])
        Path(paths[4]).write_text(json.dumps(r.VersionedProvisionalMemoryV2(Z.copy()).save_state()))
        return paths

    import round135_worker as prev
    def snapshot(a,label):
        st=r.ImmutableIndexStoreV2.load_checkpoint(a[3])
        m=r.VersionedProvisionalMemoryV2.load_state(json.loads(Path(a[4]).read_text())).mem
        db=sqlite3.connect(a[2])
        rows=db.execute("select idempotency_key,version from publications order by version").fetchall()
        db.close()
        print(label,'memory',m[0,0],'index',float(st._Y[0,0]),'version',st._version,'keys',list(st._committed_keys),'journal',rows)

    for init in (0.,.125,-.125,.1):
        for prior in (0,1):
            a=setup(str(init)+str(prior),init)
            print('origin',init,'valid predecessors',prior)
            if prior:
                assert old.unified_staged_worker_v134(*a,'S','prior',0,1,0,x,.3*x,X,X,ids)['decision']=='accept'
            try: old.unified_staged_worker_v134(*a,'S','',0,prior+1,prior,x,.3*x,X,X,ids)
            except ValueError as ex: assert 'idempotency_key' in str(ex)
            assert prev.unified_staged_worker_v135(*a,'S','child',0,prior+1,prior,x,.3*x,X,2*X,ids)['decision']=='accept'
            for run in range(2):
                result=worker(*a,'S','other',1,1,0,x,.3*x,X,X,ids)
                m=r.VersionedProvisionalMemoryV2.load_state(json.loads(Path(a[4]).read_text())).mem
                st=r.ImmutableIndexStoreV2.load_checkpoint(a[3])
                print('pass',run+1,'expected',init+.3*prior,'memory',m[0,0],'index',float(st._Y[0,0]),'spent',result['spent'])
            print('child',worker(*a,'S','child',0,prior+1,prior,x,.3*x,X,2*X,ids)['decision'])
