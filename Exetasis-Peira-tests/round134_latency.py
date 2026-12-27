"""Run with NumPy and a Git checkout of Exetasis-Peira as first argument."""
import os,sys,tempfile,subprocess,json
from pathlib import Path
import numpy as np
rev="2eb4dc5dc0e4c357e106037cc468ccc687833dfd"
with tempfile.TemporaryDirectory() as td:
    for f in ['research_round126.py','round134_worker.py','research_round134_part2.py','research_round124.py','research_round134.py','manifold_v1.py','manifold_v2.py']:
        (Path(td)/f).write_bytes(subprocess.check_output(['git','-C',sys.argv[1],'show',rev+':'+f]))
    sys.path.insert(0,td)
    import research_round134 as r


    path=Path(td)/'research_round134_part2.py'
    path.write_bytes(path.read_bytes().replace(b'import resource\n',b''))
    import research_round134_part2 as p,inspect,time,random
    import ctypes as c
    from ctypes import wintypes as w
    src=inspect.getsource(p.run_6_isolated_storage_20_runs).split('    pols =')[0]
    exec(src+'    return D,Q,cand_id,fp32_top1\n',vars(p))
    D,Q,idx,oracle=p.run_6_isolated_storage_20_runs()

    scan=src[src.index('    cur_sc ='):]
    exec('def candidates(Q,pk,sc):\n    N,d,n_q,chunk=100000,384,len(Q),4096\n'+scan+'    return cand_id\n',vars(p))
    pk,sc=p._pack_int4(D)
    path=Path(td)/'data.bin'
    D.tofile(path)
    mm=np.memmap(path,mode='r',dtype=np.float32,shape=D.shape)
    _=mm.sum()
    try:
        for b in [1,10,50]:
            # Each clock starts with already encoded query vectors.
            elapsed=[]
            for offset in range(0,20*b,b):
                sub=np.arange(offset,offset+b)%len(Q)
                queries=Q[sub]
                start=time.perf_counter()
                rows=p.candidates(queries,pk,sc)
                hits=[row[np.argmax(mm[row]@q)] for row,q in zip(rows,queries)]
                elapsed.append((time.perf_counter()-start)*1e3)
                assert np.array_equal(oracle[sub],hits)
            print('batch',b,'20 runs exact, p50/p95 whole batch ms',np.percentile(elapsed,[50,95]),'median ms per query',np.median(elapsed)/b)
    finally:
        del mm
