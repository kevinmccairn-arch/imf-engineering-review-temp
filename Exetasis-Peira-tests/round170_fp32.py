"""FP32 timing control only. Use OPENBLAS_NUM_THREADS=2 before starting Python."""
import numpy as np
import time, os
rng=np.random.default_rng(170)
x=rng.standard_normal((50000,384),dtype=np.float32)
queries=rng.standard_normal((65,384),dtype=np.float32)
print("Synthetic FP32",x.shape,"OpenBLAS threads",os.getenv("OPENBLAS_NUM_THREADS"))
for fraction in (1,.5,.1):
    ids=np.flatnonzero(rng.random(len(x))<fraction)
    start=time.perf_counter()
    packed=x if fraction==1 else x[ids]
    setup=1000*(time.perf_counter()-start)
    times=[[],[]]
    for i,q in enumerate(queries):
        result={}
        for branch in rng.permutation(2):
            start=time.perf_counter()
            if branch==0:
                scores=x[ids]@q
                winners=ids[np.lexsort((ids,-scores))[:10]]
            else:
                scores=packed@q
                threshold=np.partition(scores,-10)[-10]
                keep=np.flatnonzero(scores>=threshold)
                winners=ids[keep[np.lexsort((ids[keep],-scores[keep]))[:10]]]
            if i: times[branch].append(1000*(time.perf_counter()-start))
            result[branch]=winners
        np.testing.assert_array_equal(result[0],result[1])
    print("eligible",len(ids),"setup ms",round(setup,3),"median ms gather+sort vs reused+partial",np.round(np.median(times,axis=1),3),"matched 64/64")
