"""Run with NumPy and a Git checkout of Exetasis-Peira as first argument."""
import os,sys,tempfile,subprocess,json
from pathlib import Path
import numpy as np
rev="b458c9fb4d067508b8cb375a92bcc2e9a0f6f859"
with tempfile.TemporaryDirectory() as td:
    for f in ['research_round130.py','manifold_v1.py','manifold_v2.py']:
        (Path(td)/f).write_bytes(subprocess.check_output(['git','-C',sys.argv[1],'show',rev+':'+f]))
    sys.path.insert(0,td)
    import research_round130 as r


    root=Path(td)
    bids=np.repeat(np.arange(32),2)
    X=np.eye(4)[bids%4]
    Y=X.copy()
    Y[:16]=0
    def trial(key,n):
        return r._run_durable_staged_prop(str(root/'risk.db'),str(root/'stage.db'),key,X[:2*n],Y[:2*n],bids[:2*n])
    print('8 supplied, returned',trial('partial',8))
    with r.sqlite3.connect(root/'stage.db') as db:
        print('stage rows, distinct prefixes',db.execute('select count(*),count(distinct prefix_hash) from stages').fetchone())
    db.close()
    try: print('append',trial('partial',32))
    except ValueError as e: print('append blocked',e)
    root=Path(td)/'fresh'
    root.mkdir()
    print('complete input, fresh store same proposal',trial('partial',32))
    print('16 supplied, returned',trial('another',16))
