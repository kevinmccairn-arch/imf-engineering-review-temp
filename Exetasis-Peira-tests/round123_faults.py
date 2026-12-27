"""Run with NumPy and a Git checkout of Exetasis-Peira as first argument."""
import os,sys,tempfile,subprocess,json
from pathlib import Path
import numpy as np
rev="6ced645505355877c9ee051289bcfa37cb260a05"
with tempfile.TemporaryDirectory() as td:
    for f in ['research_round123.py','manifold_v1.py','manifold_v2.py']:
        (Path(td)/f).write_bytes(subprocess.check_output(['git','-C',sys.argv[1],'show',rev+':'+f]))
    sys.path.insert(0,td)
    import research_round123 as r
    X=np.eye(4)[np.repeat(np.arange(8)%4,2)]
    q=[1.,0.,0.,0.]
    for mode in ['before_memory','after_memory','foreign','cache_gap','missing_direction']:
        root=Path(td)/mode
        root.mkdir()
        led,dec,pub,idx,mem=[str(root/f) for f in ['led.db','dec.db','pub.db','idx.npz','mem.json']]
        r._init_ckpt(Path(idx))
        def call(v,session='A',cut='',cap=1000):
            x=X.copy()
            query=q
            if mode=='missing_direction':
                x[:,3]=0
                query=[1.,0.,0.,1.]
            args=[led+session,dec,pub,idx,mem,session,f'doc:v{v}',0,v,q,x.tolist(),(.8*x).tolist(),np.repeat(np.arange(8),2).tolist(),query]
            code="""import research_round123 as r,os
from pathlib import Path
cut=%r
replace=os.replace
write=Path.write_text
def swap(src,dst,*a,**kw):
    if str(dst).endswith('mem.json') and cut=='before_memory': os._exit(73)
    replace(src,dst,*a,**kw)
    if str(dst).endswith('mem.json') and cut=='after_memory': os._exit(73)
def gap(self,*args,**kw):
    if cut=='cache_gap' and self.parent.name=='iv_cache': os._exit(73)
    return write(self,*args,**kw)
os.replace=swap
Path.write_text=gap
try: print(r._worker_v123(*%r,max_evals=%d))
except (FileNotFoundError,PermissionError) as exc: print(type(exc).__name__)
"""%(cut,args,cap)
            p=subprocess.run([sys.executable,'-B','-c',code],cwd=td,capture_output=True,text=True)
            assert p.returncode==(73 if cut else 0),p.stderr
            print(session,v,p.stdout.strip() or 'exit 73')
        print(mode)
        if mode=='foreign':
            call(1)
            call(2,'B')
        elif mode=='missing_direction':
            call(1)
        else:
            call(1,cut=mode,cap=1 if mode=='cache_gap' else 1000)
            if mode=='after_memory': call(2)
            call(1)
        value=r.VersionedProvisionalMemoryV2.load_state(json.loads(Path(mem).read_text())).mem[0,0] if Path(mem).exists() else 'absent'
        st=r.ImmutableIndexStoreV2.load_checkpoint(Path(idx))
        log=[(row['ver'],row['vid'],sid) for sid in 'AB' for row in r.PublicationJournal(pub,session_id=sid).list_records()]
        print('mem',value,'index',st._Y[0,0],'journal (version,revision,session)',sorted(log))
