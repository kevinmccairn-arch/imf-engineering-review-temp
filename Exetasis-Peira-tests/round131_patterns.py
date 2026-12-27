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


    rng=np.random.default_rng(131300)
    ids=np.repeat(np.arange(8),2)
    X=np.eye(4)[ids%4]
    x=np.eye(4)[0]
    from collections import Counter
    patterns=Counter()
    for i in range(10000):
        m=np.zeros(4)
        pattern=''
        for j,off in enumerate([.8,.15,0.],1):
            truth=m+off*x
            Y=X@np.diag(truth)+rng.normal(0,.125,(8,4))[ids]+rng.normal(0,.25*np.sqrt(.75),(16,4))
            d=r.verify_probe_only_interval_bound(x,m,.3*x,X,Y,ids,alpha=.05/(j*(j+1)),max_evals=200,two_sided_bound=True)[0]
            if d=='accept':
                m+=.3*x
                pattern+=str(j)
        patterns[pattern]+=1
    print('accepted proposal numbers by session, reconstructed from seed',patterns)
    print('predicted sessions with fid mismatch',sum(v for k,v in patterns.items() if len(k)>1))
    print('predicted mismatched records',sum(v*max(0,len(k)-1) for k,v in patterns.items()))
