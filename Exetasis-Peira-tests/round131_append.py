"""Run with NumPy and a Git checkout of Exetasis-Peira as first argument."""
import os,sys,tempfile,subprocess,json
from pathlib import Path
import numpy as np
rev="9030924a104629b4d09eb747bbe8118f9fa7cc2b"
with tempfile.TemporaryDirectory() as td:
    for f in ['research_round131_part2.py','research_round124.py','research_round131.py','manifold_v1.py','manifold_v2.py']:
        (Path(td)/f).write_bytes(subprocess.check_output(['git','-C',sys.argv[1],'show',rev+':'+f]))
    sys.path.insert(0,td)
    import research_round131 as r


    import research_round131_part2 as p, research_round124 as base
    ids=np.repeat(np.arange(32),2)
    X=np.eye(4)[ids%4]
    Y=X.copy()
    Y[:16]=0
    def paths(name):
        root=Path(td)/name
        root.mkdir()
        return [str(root/f) for f in ('risk.db','stage.db','pub.db','idx.npz','mem.json')]
    def setup(name,value):
        files=paths(name)
        mig=base.RollingIndexMigrator()
        mig.mu_nat,mig.sd_nat,mig.mu_mig,mig.sd_mig=0.,1.,0.,1.
        z=np.zeros((4,4),np.float32)
        z[0,0]=value
        p.ImmutableIndexStoreV2(mig,z,z.copy(),np.zeros(4,dtype=bool)).save_checkpoint(files[3])
        Path(files[4]).write_text(json.dumps(p.VersionedProvisionalMemoryV2(z.astype(float)).save_state()))
        return files
    a=paths('partial')
    for n in [16,64]:
        print('R130 prefix',n//2,r._run_staged_append_safe(*a[:2],'P',X[:n],Y[:n],ids[:n]))
    print('fresh',r._run_staged_append_safe(*paths('fresh')[:2],'P',X,Y,ids))
    uneven=ids[:16].copy()
    uneven[-1]=6
    print('batch multiplicities',np.bincount(uneven),r._run_staged_append_safe(*paths('uneven')[:2],'P',X[:16],Y[:16],uneven))
    a=setup('worker',0)
    for n in [14,16]:
        try: print('worker',n//2,p._staged_publish_worker(*a,'P',X[:n],Y[:n],ids[:n]))
        except ValueError as e: print('worker',n//2,type(e).__name__,str(e)[:100])
    for v in (0.,.625):
        a=setup(str(v),v)
        for retry in range(2):
            rec=p._staged_publish_worker(*a,'P',X,Y,ids)
            m=p.VersionedProvisionalMemoryV2.load_state(json.loads(Path(a[4]).read_text())).mem
            idx=p.ImmutableIndexStoreV2.load_checkpoint(a[3])
            print('start',v,'attempt',retry+1,rec,'memory',m[0,0],'index',idx._Y[0,0],'version',idx._version,'parity',np.allclose(m,idx._Y))
