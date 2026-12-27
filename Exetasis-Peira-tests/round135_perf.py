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

    import research_round135 as p,time
    rng=np.random.default_rng(135500)
    D=p._norm_rows(rng.normal(size=(100000,384))).astype(np.float32)
    pk,sc=p._pack_int4(D)
    t=time.perf_counter()
    pre=np.empty_like(D)
    chunk=4096
    for j in range(0,len(D),chunk):
        pre[j:j+chunk]=p._norm_rows(p._unpack_int4(pk[j:j+chunk],sc[j:j+chunk]))
    print('decode ms',(time.perf_counter()-t)*1000,'packed+scales bytes',pk.nbytes+sc.nbytes,'decoded bytes',pre.nbytes,'original bytes',D.nbytes)
    for bs in (1,10,50):
        Q=p._norm_rows(D[:bs]+.35*rng.normal(size=(bs,384))).astype(np.float32)
        oracle=np.argmax(Q@D.T,axis=1)
        def scan(blocks):
            values=np.full((bs,16),-np.inf,dtype=np.float32)
            ids=np.zeros((bs,16),dtype=int)
            for j in range(0,len(D),chunk):
                scores=Q@blocks[j:j+chunk].T
                part=np.argpartition(-scores,15,axis=1)[:,:16]
                sv=np.hstack([values,np.take_along_axis(scores,part,axis=1)])
                si=np.hstack([ids,j+part])
                best=np.argpartition(-sv,15,axis=1)[:,:16]
                values=np.take_along_axis(sv,best,axis=1)
                ids=np.take_along_axis(si,best,axis=1)
            return ids
        names=['predecoded+rerank','original+rerank','original-matmul']
        data={name:[] for name in names}
        for repeat in range(21):
            for name in np.roll(names,repeat%3):
                t=time.perf_counter()
                if name==names[2]:
                    got=np.argmax(Q@D.T,axis=1)
                else:
                    ids=scan(pre if name==names[0] else D)
                    got=np.array([c[np.argmax(D[c]@q)] for c,q in zip(ids,Q)])
                elapsed=(time.perf_counter()-t)*1000
                if repeat: data[name].append(elapsed)
                assert np.array_equal(got,oracle)
        for name in names: print(bs,name,'exact',bs,'p50/p95 ms',np.round(np.percentile(data[name],[50,95]),3))
