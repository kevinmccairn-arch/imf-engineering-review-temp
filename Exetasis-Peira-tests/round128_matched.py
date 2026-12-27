"""Run with NumPy and a Git checkout of Exetasis-Peira as first argument."""
import os,sys,tempfile,subprocess,json
from pathlib import Path
import numpy as np
rev="fcf20bcf9fea4f563c80347d6d06414032eb6cf8"
with tempfile.TemporaryDirectory() as td:
    for f in ['research_round128_part2.py','research_round126.py','research_round126_part2.py','research_round124.py','manifold_v1.py','manifold_v2.py']:
        (Path(td)/f).write_bytes(subprocess.check_output(['git','-C',sys.argv[1],'show',rev+':'+f]))
    sys.path.insert(0,td)
    import research_round124 as r
    from manifold_v2 import verify_probe_only_interval_bound as verify
    ids=np.repeat(np.arange(32),2)
    X=np.eye(4)[ids%4]
    x=np.eye(4)[0]
    def test(n,alpha):
        return verify(x,np.zeros(4),.3*x,X[:2*n],Y[:2*n],ids[:2*n],alpha=alpha,max_evals=200,two_sided_bound=True)[0]
    Y=10*X
    print('4 batches strong signal:',test(4,.025))
    alphas=[.05/(j*(j+1)) for j in [1,2,3]]
    for beta in [.15,.4,.5,.6]:
        g=np.random.default_rng(129800+int(100*beta))
        rows=[]
        for _ in range(2000):
            Y=beta*X+g.normal(0,.125,(32,4))[ids]+g.normal(0,.25*np.sqrt(.75),(64,4))
            fixed=[test(n,sum(alphas))=='accept' for n in (8,16,32)]
            for n,a in zip((8,16,32),alphas):
                hit=test(n,a)=='accept'
                if hit: break
            rows.append(fixed+[hit,n])
        arr=np.array(rows)
        diff=arr[:,3]-arr[:,1]
        print(beta,'fixed8 fixed16 fixed32 staged meanB',arr.mean(0),'paired staged-minus-16 95% normal CI',np.round(diff.mean()+np.array([-1,1])*1.96*diff.std(ddof=1)/np.sqrt(len(arr)),4))
