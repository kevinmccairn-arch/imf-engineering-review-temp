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


    from itertools import permutations
    rng=np.random.default_rng(131030)
    ids=np.repeat(np.arange(32),2)
    X=np.eye(4)[ids%4]
    q=np.eye(4)[0]
    orders=list(permutations([0.,.15,.8]))
    n=300
    for signal in (.4,.8):
        rows=np.zeros((6,n,5))
        for i in range(n):
            noise=rng.normal(0,.125,(3,32,4))[:,ids]+rng.normal(0,.25*np.sqrt(.75),(3,64,4))
            for k,order in enumerate(orders):
                m=np.zeros(4)
                for j,key in enumerate(order,1):
                    off=signal if key==.8 else key
                    truth=m+off*q
                    Y=X@np.diag(truth)+noise[[0.,.15,.8].index(key)]
                    for B,w in ((8,6),(16,2),(32,1)):
                        d=r.verify_probe_only_interval_bound(q,m,.3*q,X[:2*B],Y[:2*B],ids[:2*B],alpha=.05*w/(9*j*(j+1)),max_evals=200,two_sided_bound=True)[0]
                        if d=='accept':
                            rows[k,i,[.8,.15,0.].index(key)]=1
                            m=m+.3*q
                            break
                    rows[k,i,3]+=B
                    rows[k,i,4]+=d=='defer'
        print('signal',signal,'n',n,'order (0.8 denotes signal), useful, neutral, harmful, total batches, final defers')
        for k,order in enumerate(orders):
            print(order,rows[k].sum(0).astype(int))
        diff=rows[4,:,0]-rows[0,:,0]
        print('first minus third, paired mean and approx 95% interval',diff.mean(),diff.mean()+np.array([-1,1])*1.96*diff.std(ddof=1)/np.sqrt(n))
