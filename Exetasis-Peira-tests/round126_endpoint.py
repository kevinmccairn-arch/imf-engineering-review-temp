"""Run with NumPy and a Git checkout of Exetasis-Peira as first argument."""
import os,sys,tempfile,subprocess,json
from pathlib import Path
import numpy as np
rev="833d58afe2c0668d3cbdb2ee0b2c597df166195c"
with tempfile.TemporaryDirectory() as td:
    for f in ['research_round126.py','research_round126_part2.py','research_round124.py','manifold_v1.py','manifold_v2.py']:
        (Path(td)/f).write_bytes(subprocess.check_output(['git','-C',sys.argv[1],'show',rev+':'+f]))
    sys.path.insert(0,td)
    import research_round124 as r
    import manifold_v2 as v
    ids=np.repeat(np.arange(9),[128]+[1]*8)
    X=np.ones((len(ids),1))
    y=np.full_like(X,.8)
    def verify(Y,st=None,cap=1000):
        return v.verify_probe_only_interval_bound(np.ones(1),np.zeros(1),np.array([.3]),X,Y,ids,alpha=.025,max_evals=cap,two_sided_bound=True,state=st,return_state=True)
    old=verify(y,cap=1)
    print('prior cap one',old[:4])
    assert old[0]=='defer'
    for a in [0.,.05,.1,.2,.8]:
        new=y.copy()
        new[ids==0]=a
        print(a,'clean',verify(new)[:4],'old state',verify(new,old[-1])[:4])
