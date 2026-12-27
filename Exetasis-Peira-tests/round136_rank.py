"""Run with NumPy and a Git checkout of Exetasis-Peira as first argument."""
import os,sys,tempfile,subprocess,json
from pathlib import Path
import numpy as np
rev="c7c521d70bfb246c370450c914f295b4396238db"
with tempfile.TemporaryDirectory() as td:
    for f in ['research_round126.py','round134_worker.py','round136_worker.py','research_round136_part2.py','research_round136.py','research_round134_part2.py','research_round124.py','research_round134.py','manifold_v1.py','manifold_v2.py']:
        (Path(td)/f).write_bytes(subprocess.check_output(['git','-C',sys.argv[1],'show',rev+':'+f]))
    sys.path.insert(0,td)
    import research_round136_part2 as p
    import time
    norm=lambda a:p._norm_rows(a).astype(np.float32)
    rng=np.random.default_rng(136500)
    D=norm(rng.normal(size=(100000,384)))
    Q=norm(D[:1000]+.35*rng.normal(size=(1000,384)))
    def test(D,Q,label):
        pk,sc=p._pack_int4(D)
        P=norm(p._unpack_int4(pk,sc))
        print(label,'packed+scales, decoded, original bytes',pk.nbytes+sc.nbytes,P.nbytes,D.nbytes)
        ranks=[]
        for q in np.array_split(Q,20):
            ref=np.argmax(q@D.T,axis=1)
            scores=q@P.T
            ranks.extend((1+(scores>scores[np.arange(len(q)),ref,None]).sum(axis=1)).tolist())
        print('FP32 winner rank under decoded scores, max',max(ranks),'within k',[(k,sum(r<=k for r in ranks)) for k in (1,4,16,32,64,100)])
        if label!='original': return
        for bs in (1,10,50):
            times=[[],[]]
            for j in range(21):
                q=Q[j*bs:(j+1)*bs] if j<20 else Q[:bs]
                for m in (j%2,1-j%2):
                    t=time.perf_counter()
                    if m:
                        c=np.argpartition(-(q@P.T),15,axis=1)[:,:16]
                        win=np.array([i[np.argmax(D[i]@v)] for v,i in zip(q,c)])
                    else: ref=np.argmax(q@D.T,axis=1)
                    if j: times[m].append((time.perf_counter()-t)*1000)
                assert np.array_equal(win,ref)
            print(bs,'ms p50/p95 direct, predecoded+rerank',np.percentile(times,[50,95],axis=1).T.round(3).tolist())
    test(D,Q,'original')
    del D
    C=norm(rng.normal(size=(1000,384)))
    Q=norm(C+.02*rng.normal(size=C.shape))
    for sigma in (.01,.003):
        D=norm(np.repeat(C,100,axis=0)+sigma*rng.normal(size=(100000,384)))
        test(D,Q,'100 siblings sigma '+str(sigma))
