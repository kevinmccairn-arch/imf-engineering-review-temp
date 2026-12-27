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
    import inspect,research_round126_part2 as m
    src=inspect.getsource(m.run_6_learned_imbalanced_routing)
    src=src.replace("        t0 = time.perf_counter()", """        blocks=[np.ascontiguousarray(D[idx]) for idx in tiles]
        t0 = time.perf_counter()""")
    src=src.replace("vis = 0","vis = 0; rows = 0")
    src=src.replace("sc0 = D[tiles[t0_i]] @ q_i","sc0 = blocks[t0_i] @ q_i; rows += len(tiles[t0_i])")
    src=src.replace("sc = D[idx_t] @ q_i","sc = blocks[int(ti)] @ q_i; rows += len(idx_t)")
    src=src.replace("        agree = int", "        print('row skip',round(1-rows/(N*n_q),4))\n        agree = int")
    ns=vars(m).copy()
    exec(src,ns)
    ns['run_6_learned_imbalanced_routing']()
