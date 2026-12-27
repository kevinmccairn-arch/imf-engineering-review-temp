"""Run with NumPy and a Git checkout of Exetasis-Peira as first argument."""
import os,sys,tempfile,subprocess,json
from pathlib import Path
import numpy as np
rev="833d58afe2c0668d3cbdb2ee0b2c597df166195c"
with tempfile.TemporaryDirectory() as td:
    for f in ['research_round126.py','research_round126_part2.py','research_round124.py','manifold_v1.py','manifold_v2.py']:
        (Path(td)/f).write_bytes(subprocess.check_output(['git','-C',sys.argv[1],'show',rev+':'+f]))
    sys.path.insert(0,td)
    import research_round124 as r
    import inspect,research_round126 as m
    src=inspect.getsource(m.run_5_adaptive_16_to_32)
    assert '384, 250, 4096' in src
    src=src.replace('384, 250, 4096','384, 1000, 4096').replace('fp32_top1 = np.argmax(Q @ D.T, axis=1)', 'fp32_top1 = np.concatenate([np.argmax(Q[i:i+50] @ D.T, axis=1) for i in range(0,n_q,50)])')
    src=src.replace('            exp = float(','''            if int(c16[int(np.argmax(D[c16] @ Q[i]))]) != fp32_top1[i]:
                print("miss at depth 16",seed,i,"gap",float(cand_sc[i,0]-cand_sc[i,15]))
            exp = float(''')
    ns=vars(m).copy()
    exec(src,ns)
    print(ns['run_5_adaptive_16_to_32']())
