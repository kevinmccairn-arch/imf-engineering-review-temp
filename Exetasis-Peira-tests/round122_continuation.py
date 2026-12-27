"""Run with NumPy and a Git checkout of Exetasis-Peira as first argument."""
import os,sys,tempfile,subprocess,json
from pathlib import Path
import numpy as np
rev="b2ef00d0f706943c8c3a83ad85a384c12a125226"
with tempfile.TemporaryDirectory() as td:
    for f in ['research_round122.py','manifold_v1.py','manifold_v2.py']:
        (Path(td)/f).write_bytes(subprocess.check_output(['git','-C',sys.argv[1],'show',rev+':'+f]))
    sys.path.insert(0,td)
    import research_round122 as r
    X=np.eye(4)[np.repeat(np.arange(8)%4,2)]
    q=[1.,0.,0.,0.]
    for mode in ['rebase','repeat_cap','retry','stale_defer']:
        root=Path(td)/mode
        root.mkdir()
        led,dec,pub,idx,mem=[str(root/f) for f in ['led.db','dec.db','pub.db','idx.npz','mem.json']]
        r._init_ckpt(Path(idx))
        def call(v,session='A',cap=1000,cut=False):
            args=[led,dec,pub,idx,mem,session,f'doc:v{v}',0,v,q,X.tolist(),(.8*X).tolist(),np.repeat(np.arange(8),2).tolist(),q]
            code="""import research_round122 as r,os
replace=os.replace
def crash(src,dst,*a,**kw):
    replace(src,dst,*a,**kw)
    if str(dst).endswith('mem.json'): os._exit(73)
if %r: os.replace=crash
print(r._worker_v122(*%r,max_evals=%d))
"""%(cut,args,cap)
            p=subprocess.run([sys.executable,'-B','-c',code],cwd=td,capture_output=True,text=True)
            assert p.returncode==(73 if cut else 0),p.stderr
            record=r.DecisionStore(dec,session_id=session).get(f'doc:v{v}')
            print('persisted target',record['target'][0])
            print(session,v,p.stdout.strip() or 'exit 73')
        print(mode)
        if mode=='rebase':
            call(2,cap=1)
            call(1)
            call(2)
        elif mode=='repeat_cap':
            for cap in [1,1,1,1000]: call(1,cap=cap)
        else:
            call(1,cap=1 if mode=='stale_defer' else 1000)
            call(2)
            call(1)
        state=r.VersionedProvisionalMemoryV2.load_state(json.loads(Path(mem).read_text()))
        st=r.ImmutableIndexStoreV2.load_checkpoint(Path(idx))
        log=[(row['ver'],row['vid'],sid) for sid in 'AB' for row in r.PublicationJournal(pub,session_id=sid).list_records()]
        print('mem',state.mem[0,0],'index',st._Y[0,0],'journal (version,revision,session)',sorted(log))
