"""Run with NumPy and a Git checkout of Exetasis-Peira as first argument."""
import os,sys,tempfile,subprocess,json
from pathlib import Path
import numpy as np
rev="9030924a104629b4d09eb747bbe8118f9fa7cc2b"
with tempfile.TemporaryDirectory() as td:
    for f in ['research_round131_part2.py','research_round124.py','research_round131.py','manifold_v1.py','manifold_v2.py']:
        (Path(td)/f).write_bytes(subprocess.check_output(['git','-C',sys.argv[1],'show',rev+':'+f]))
    sys.path.insert(0,td)
    import research_round131 as r


    from collections import Counter
    rng=np.random.default_rng(132004)
    ids=np.repeat(np.arange(32),2)
    X=np.eye(4)[ids%4]
    x=np.eye(4)[0]
    total=Counter()
    for i in range(10000):
        m=np.zeros(4)
        seen=False
        for j,off in enumerate([.8,.15,0.],1):
            truth=m+off*x
            Y=X@np.diag(truth)+rng.normal(0,.125,(32,4))[ids]+rng.normal(0,.25*np.sqrt(.75),(64,4))
            for B,w in ((8,6),(16,2),(32,1)):
                total['reached '+str(B)]+=1
                d=r.verify_probe_only_interval_bound(x,m,.3*x,X[:2*B],Y[:2*B],ids[:2*B],alpha=.05*w/(9*j*(j+1)),max_evals=200,two_sided_bound=True)[0]
                if d=='accept':
                    m+=.3*x
                    total['accepted at '+str(B)]+=1
                    total[['useful','neutral','harmful'][j-1]]+=1
                    seen |= j>1
                    break
            total['final '+d]+=1
        total['nonimproving sessions']+=int(seen)
    print('Three-look simulation only, no persistent writes, 10000 sessions',dict(total))
