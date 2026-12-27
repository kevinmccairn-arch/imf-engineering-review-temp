"""Run with NumPy and a Git checkout of Exetasis-Peira as first argument."""
import os,sys,tempfile,subprocess,json
from pathlib import Path
import numpy as np
rev="5730328937f4b4fdc17eea27038b1ec62993ad0c"
with tempfile.TemporaryDirectory() as td:
    for f in ['research_round124.py','manifold_v1.py','manifold_v2.py']:
        (Path(td)/f).write_bytes(subprocess.check_output(['git','-C',sys.argv[1],'show',rev+':'+f]))
    # Diagnostic edits in the temporary copy only. Keep resumable budget exits intact.
    file=Path(td)/'manifold_v2.py'
    src=file.read_text(encoding='utf8')
    for arg in ['a, len(cache), -math.inf','b, len(cache), -math.inf','mid, len(cache), bound']:
        old='return _ret("defer", '+arg+')'
        assert src.count(old)==1
        src=src.replace(old,'return ("defer", '+arg+', None) if return_state else ("defer", '+arg+')')
    file.write_text(src,encoding='utf8')
    file=Path(td)/'research_round124.py'
    src=file.read_text(encoding='utf8')
    assert src.count('elif dec != "defer":')==1
    file.write_text(src.replace('elif dec != "defer":','else:'),encoding='utf8')
    sys.path.insert(0,td)
    import research_round124 as r
    matrix=r.run_1_2_3_fault_matrix()
    assert all(row['ok'] for row in matrix.values())
    for count,eps in [(16,2e-10),(1,2e-10),(16,1e-8)]:
        root=Path(td)/f'{count}_{eps}'
        root.mkdir()
        led,dec,pub,idx,mem=[str(root/f) for f in ['led.db','dec.db','pub.db','idx.npz','mem.json']]
        r._init_ckpt(Path(idx))
        ids=np.repeat(np.arange(3),[count,1,1])
        X=np.array([[1.,0.],[0.,eps],[0.,0.]])[ids]
        Y=np.zeros((len(ids),4))
        q=[1.,0.,0.,0.]
        print('count eps',count,eps)
        args=[led,dec,pub,idx,mem,'A','d:v1',0,1,q,X.tolist(),Y.tolist(),ids.tolist(),[1.,0.]]
        for i in range(2):
            code=f'import research_round124 as r; print(r._worker_v124(*{args!r}))'
            print(subprocess.check_output([sys.executable,'-B','-c',code],cwd=td,text=True).strip())
            store=r.DecisionStore(dec,session_id='A')
            iv=r._get_iv_state(store,'d:v1')
            if iv: print('pending',iv['iv_state']['pending'])
        st=r.ImmutableIndexStoreV2.load_checkpoint(Path(idx))
        assert st._version==0
        print('index version',st._version,'value',st._Y[0,0],'squared error vs zero',float(st._Y[0,0])**2)
