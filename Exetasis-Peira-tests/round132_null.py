"""Run with NumPy and a Git checkout of Exetasis-Peira as first argument."""
import os,sys,tempfile,subprocess,json
from pathlib import Path
import numpy as np
rev="486acb3d560a21fbedd4356b3963d61ef6f6dde1"
with tempfile.TemporaryDirectory() as td:
    for f in ['research_round132_part2.py','research_round124.py','research_round132.py','manifold_v1.py','manifold_v2.py']:
        (Path(td)/f).write_bytes(subprocess.check_output(['git','-C',sys.argv[1],'show',rev+':'+f]))
    sys.path.insert(0,td)
    import research_round132 as r


    from collections import Counter
    n=30000
    rng=np.random.default_rng(133501)
    ids=np.repeat(np.arange(32),2)
    X=np.eye(4)[ids%4]
    x=np.eye(4)[0]
    counts=Counter()
    for _ in range(n):
        Y=.15*X+rng.normal(0,.125,(32,4))[ids]+rng.normal(0,.25*np.sqrt(.75),(64,4))
        for B,w in ((8,1),(16,2),(32,6)):
            d=r.verify_probe_only_interval_bound(x,0*x,.3*x,X[:2*B],Y[:2*B],ids[:2*B],alpha=.025*w/9,max_evals=200,two_sided_bound=True)[0]
            if d=='accept':
                counts[B]+=1
                break
        counts[d]+=1
    k=counts['accept']
    print('held out 1:2:6 beta=.15 rho=.25 alpha=.025',n,counts,'rate',k/n,'one-sided Wilson 95 upper',r._wilson_upper_95(k,n))
