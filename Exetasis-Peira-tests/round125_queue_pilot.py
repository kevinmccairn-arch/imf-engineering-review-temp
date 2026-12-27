"""Run with NumPy and a Git checkout of Exetasis-Peira as first argument."""
import os,sys,tempfile,subprocess,json
from pathlib import Path
import numpy as np
rev="ee4d1f001346907d52a3ae85b52fa2b8f1a2c8ab"
with tempfile.TemporaryDirectory() as td:
    for f in ['research_round124.py','manifold_v1.py','manifold_v2.py']:
        (Path(td)/f).write_bytes(subprocess.check_output(['git','-C',sys.argv[1],'show',rev+':'+f]))
    # Diagnostic only. Trust endpoint data but reconstruct the traversal on resume.
    f=Path(td)/'manifold_v2.py'
    src=f.read_text(encoding='utf8')
    marker='        worst_rho = float(state.get("worst_rho", rho_lo_f))'
    assert src.count(marker)==1
    f.write_text(src.replace(marker,'        pending = [(rho_lo_f, rho_hi_f)]\n'+marker),encoding='utf8')
    sys.path.insert(0,td)
    import research_round124 as r
    import sqlite3
    ids=np.repeat(np.arange(9),[128]+[1]*8)
    X=np.ones((len(ids),1))
    Y=np.zeros((len(ids),4))
    Y[ids==0,0]=.8
    for mode in ['intact','empty','partial','wrong','positive']:
        root=Path(td)/mode
        root.mkdir()
        led,dec,pub,idx,mem=[str(root/f) for f in ['led.db','dec.db','pub.db','idx.npz','mem.json']]
        r._init_ckpt(Path(idx))
        if mode=='positive': Y[:,0]=.8
        args=[led,dec,pub,idx,mem,'A','d:v1',0,1,[1.,0.,0.,0.],X.tolist(),Y.tolist(),ids.tolist(),[1.]]
        first=r._worker_v124(*args,max_evals=1)
        assert first['decision']=='defer'
        # Fault injection on an isolated temporary database only.
        with sqlite3.connect(dec) as db:
            obj=json.loads(db.execute("SELECT state_json FROM iv_states").fetchone()[0])
            print(mode,'original',obj['pending'])
            if mode=='empty': obj['pending']=[]
            if mode=='partial': obj['pending']=[[0.,.015625]]
            if mode=='wrong': obj['pending']=[[0.,0.]]
            if mode!='intact': db.execute("UPDATE iv_states SET state_json=?",(json.dumps(obj),))
        db.close()
        print(r._worker_v124(*args,max_evals=1000))
        assert r.ImmutableIndexStoreV2.load_checkpoint(Path(idx))._version==int(mode=='positive')
        print('index',r.ImmutableIndexStoreV2.load_checkpoint(Path(idx))._Y[0,0])
