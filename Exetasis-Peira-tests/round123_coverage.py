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
    import manifold_v2 as v
    X[:,3]=0
    ids=np.repeat(np.arange(8),2)
    m=np.zeros(4)
    delta=np.array(q)*.3
    for x in [np.array(q),np.array([1.,0.,0.,1.])]:
        print('query',x)
        for a in [-1.,1.]:
            W=.8*np.eye(4)
            W[3,0]=a
            y=x@W
            assert np.array_equal(X@W,.8*X)
            print('unmeasured coefficient',a,'squared error change',np.round(np.sum((delta-y)**2)-np.sum(y**2),5))
        inputs=x,m,delta,X,.8*X,ids
        print('module',v.verify_probe_only_interval_bound(*inputs,alpha=.025,two_sided_bound=True)[0])
        print('resumable',r._resumable_probe_verify(*inputs,alpha=.025)[0])
