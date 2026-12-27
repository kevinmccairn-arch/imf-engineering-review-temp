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

    def pages(ids):
        sizes=[]
        for row in ids:
            ranges=[]
            for k in sorted(map(int,row)):
                first=k*1536//4096
                stop=((k+1)*1536+4095)//4096
                if ranges and first<=ranges[-1][1]:
                    ranges[-1][1]=max(ranges[-1][1],stop)
                else: ranges.append([first,stop])
            sizes.append([len(ranges),sum(b-a for a,b in ranges)])
        return np.sum(sizes,axis=0)
    print('upstream calls and 4KiB pages',pages(idx))
    # New synthetic corpus. Compare physical row permutations for identical candidate IDs.
    del D
    rng=np.random.default_rng(135006)
    centers=p._norm_rows(rng.normal(size=(1000,384))).astype(np.float32)
    D=p._norm_rows(centers.repeat(100,axis=0)+rng.normal(0,.04,(100000,384))).astype(np.float32)
    Q=p._norm_rows(D[rng.choice(len(D),250,replace=False)]+rng.normal(0,.03,(250,384))).astype(np.float32)
    oracle=(Q@D.T).argmax(axis=1)
    pk,sc=p._pack_int4(D)
    scan=src[src.index('    cur_sc ='):]
    exec('def candidates(Q,pk,sc):\n    N,d,n_q,chunk=100000,384,len(Q),4096\n'+scan+'    return cand_id\n',vars(p))
    idx=p.candidates(Q,pk,sc)
    hits=sum(row[np.argmax(D[row]@q)]==winner for row,q,winner in zip(idx,Q,oracle))
    print('cluster fixture FP32 winner agreement',hits,'/ 250')
    shuffled=rng.permutation(len(D))
    for k in (4,8,16):
        print('k',k,'ordered calls/pages',pages(idx[:,:k]),'shuffled calls/pages',pages(shuffled[idx[:,:k]]))
