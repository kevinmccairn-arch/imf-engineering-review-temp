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


    # Same noise per trial across positions and schedules. One independent design per seed.
    ids=np.repeat(np.arange(64),2)
    X=np.eye(4)[ids%4]
    x=np.eye(4)[0]
    n=500
    for j in (10,100,1000):
        alpha=.15/((j+2)*(j+3))
        rng=np.random.default_rng(131901)
        rows=[]
        for _ in range(n):
            Y=.5*X+rng.normal(0,.125,(64,4))[ids]+rng.normal(0,.25*np.sqrt(.75),(128,4))
            def score(sizes,weights):
                for B,w in zip(sizes,weights):
                    d=r.verify_probe_only_interval_bound(x,0*x,.3*x,X[:2*B],Y[:2*B],ids[:2*B],alpha=alpha*w,max_evals=200,two_sided_bound=True)[0]
                    if d=='accept': break
                return [int(d=='accept'),B,int(d=='defer')]
            w=[6/9,2/9,1/9]
            rows.append([score([8,16,32],w),score([32],[1]),score([8,16,32],w[::-1]),score([16,32,64],w),score([64],[1])])
        a=np.array(rows)
        print('j',j,'alpha',alpha,'power / batches / final defer rate')
        for label,v in zip(['621','fixed32','126','621-double','fixed64'],a.mean(axis=0)): print(label,v)
        for k in (1,2,3):
            diff=a[:,k,0]-a[:,0,0]
            print('vs 621 arm',k,'paired gain',round(diff.mean(),4),'approx 95% CI',np.round(diff.mean()+np.array([-1,1])*1.96*diff.std(ddof=1)/np.sqrt(n),4))
