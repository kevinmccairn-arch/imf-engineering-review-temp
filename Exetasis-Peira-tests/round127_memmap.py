"""Run with NumPy and a Git checkout of Exetasis-Peira as first argument."""
import os,sys,tempfile,subprocess,json
from pathlib import Path
import numpy as np
rev="bdb7f54dd75d0845cd0704fcae636bf941d68977"
with tempfile.TemporaryDirectory() as td:
    for f in ['research_round127_part3.py','research_round126.py','research_round126_part2.py','research_round124.py','manifold_v1.py','manifold_v2.py']:
        (Path(td)/f).write_bytes(subprocess.check_output(['git','-C',sys.argv[1],'show',rev+':'+f]))
    sys.path.insert(0,td)
    import research_round124 as r
    import inspect,research_round127_part3 as m
    src=inspect.getsource(m.run_5_cold_fp32_memmap)
    src=src[:src.index('        l16,')]+"""        import itertools
        timings=[[[] for _ in range(3)] for _ in range(3)]
        hits=np.zeros(3,int)
        orders=list(itertools.permutations(range(3)))
        for i,q in enumerate(Q):
            for pos,policy in enumerate(orders[i%6]):
                t=time.perf_counter()
                depth=(16 if policy==0 else 32) if policy<2 else (32 if cand_sc[i,0]-cand_sc[i,15]<.05 else 16)
                chosen=cand_id[i,:depth]
                winner=chosen[np.argmax(D_mm[chosen]@q)]
                timings[policy][pos].append(1000*(time.perf_counter()-t))
                hits[policy]+=int(winner==fp32_top1[i])
        del D_mm
        print("hits",hits)
        for name,series in zip(("16","32","adaptive"),timings):
            print(name, "p95 ms first,second,third", np.round([np.percentile(a,95) for a in series],5))
"""
    ns=vars(m).copy()
    exec(src,ns)
    ns['run_5_cold_fp32_memmap']()
