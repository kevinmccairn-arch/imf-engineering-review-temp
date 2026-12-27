"""Run with NumPy and a Git checkout of Exetasis-Peira as first argument."""
import os,sys,tempfile,subprocess,json
from pathlib import Path
import numpy as np
rev="789ae9f2a36e925d37682708ce87d0d5b9b3cb8c"
with tempfile.TemporaryDirectory() as td:
    for f in ['research_round126.py','round134_worker.py','round135_worker.py','research_round135_part2.py','research_round135.py','research_round134_part2.py','research_round124.py','research_round134.py','manifold_v1.py','manifold_v2.py']:
        (Path(td)/f).write_bytes(subprocess.check_output(['git','-C',sys.argv[1],'show',rev+':'+f]))
    sys.path.insert(0,td)
    import research_round134 as r

    import round135_worker as new, round134_worker as old

    import research_round135_part2 as p,inspect,time
    src=inspect.getsource(p.run_6_unsupervised_layout_locality).split('    # Unsupervised')[0]
    for sigma in (.15,.04):
        exec(src.replace('0.15 *',f'{sigma} *')+'    return D_rand,Q,assign[perm_rand],rng\n',vars(p))
        D,Q,labels,rng=p.run_6_unsupervised_layout_locality()
        scores=Q@D.T
        idx=np.argsort(-scores,axis=1)[:,:16]
        del scores
        def measure(layout):
            forward=np.argsort(layout,kind='stable')
            inv=np.argsort(forward)
            assert np.array_equal(forward[inv[idx]],idx)
            result=[p._merged_stats(c,1536) for c in inv[idx]]
            return sum(len(a) for a,b in result),sum(b for a,b in result)
        print('sigma',sigma,'mean distinct true clusters per top16',np.mean([len(np.unique(labels[c])) for c in idx]))
        print('random calls/pages',measure(np.arange(len(D))),'label control',measure(labels))
        for k in (128,1000):
            start=time.perf_counter()
            cent=D[rng.choice(len(D),size=k,replace=False)].copy()
            def classify():
                return np.concatenate([np.argmax(D[j:j+4096]@cent.T,axis=1) for j in range(0,len(D),4096)])
            for _ in range(3):
                lbl=classify()
                sums=np.zeros_like(cent)
                order=np.argsort(lbl,kind='stable')
                bounds=np.r_[0,np.cumsum(np.bincount(lbl,minlength=k))]
                for j in range(k):
                    block=order[bounds[j]:bounds[j+1]]
                    sums[j]=D[block].mean(0) if len(block) else cent[j]
                cent=p._norm_rows(sums).astype(np.float32)
            lbl=classify()
            print('k',k,'fit seconds',round(time.perf_counter()-start,3),'calls/pages',measure(lbl))
