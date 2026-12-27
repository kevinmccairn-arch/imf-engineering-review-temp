"""Run with NumPy and a Git checkout of Exetasis-Peira as first argument."""
import os,sys,tempfile,subprocess,json
from pathlib import Path
import numpy as np
rev="ea61ee2514e33a174e3684a66d6ec399d4ca8cc1"
with tempfile.TemporaryDirectory() as td:
    for f in ['research_round119.py','manifold_v1.py','manifold_v2.py']:
        (Path(td)/f).write_bytes(subprocess.check_output(['git','-C',sys.argv[1],'show',rev+':'+f]))
    sys.path.insert(0,td)
    import research_round119 as r
    X=np.eye(4)[np.repeat(np.arange(8)%4,2)]
    q=[1.,0.,0.,0.]
    for mode in ['recover_first','writer_first','defer','uncapped']:
        root=Path(td)/mode
        root.mkdir()
        led,dec,pub,idx,mem=[str(root/f) for f in ['led.db','dec.db','pub.db','idx.npz','mem.json']]
        r._init_ckpt(Path(idx))
        def args(v):
            return [led,dec,pub,idx,mem,'s',f'doc:v{v}',0,v,q,X.tolist(),(.8*X).tolist(),np.repeat(np.arange(8),2).tolist(),q]
        def recover():
            return r.reconcile_pending(dec,pub,idx,mem,'s')
        print(mode)
        if mode in ['defer','uncapped']:
            for cap in ([1,1000] if mode=='defer' else [1000]):
                print(cap,r._safe_worker(*args(1),max_evals=cap))
            continue
        code="""import research_round119 as r,os
replace=os.replace
def cut(src,dst,*a,**kw):
    replace(src,dst,*a,**kw)
    if str(dst).endswith('mem.json'): os._exit(73)
os.replace=cut
r._safe_worker(*"""+repr(args(1))+")"
        assert subprocess.run([sys.executable,'-B','-c',code],cwd=td).returncode==73
        if mode=='recover_first': print('early recovery',recover())
        print(r._safe_worker(*args(2)))
        print('late recovery',recover(),'repeat',recover())
        state=r.VersionedProvisionalMemoryV2.load_state(json.loads(Path(mem).read_text()))
        st=r.ImmutableIndexStoreV2.load_checkpoint(Path(idx))
        log=r.PublicationJournal(pub,session_id='s').list_records()
        print('mem',state.mem[0,0],'index',st._Y[0,0],'journal revisions',[row['vid'] for row in sorted(log,key=lambda x:x['ver'])])
