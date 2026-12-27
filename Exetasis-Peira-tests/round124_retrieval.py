"""Run with NumPy and a Git checkout of Exetasis-Peira as first argument."""
import os,sys,tempfile,subprocess,json
from pathlib import Path
import numpy as np
rev="5730328937f4b4fdc17eea27038b1ec62993ad0c"
with tempfile.TemporaryDirectory() as td:
    for f in ['research_round124_part2.py','research_round124.py','manifold_v1.py','manifold_v2.py']:
        (Path(td)/f).write_bytes(subprocess.check_output(['git','-C',sys.argv[1],'show',rev+':'+f]))
    sys.path.insert(0,td)
    import research_round124_part2 as r
    import inspect
    # Retain the upstream algorithm and vary the seed and number of queries only.
    source=inspect.getsource(r.run_7_100k_streamed_rerank)
    source=source.replace('124700','125700').replace('384, 50, 4096','384, 1000, 4096').replace('/50','/1000')
    source=source.replace('fp32_top1 = np.argmax(Q @ D.T, axis=1)', '''fp32_top1 = np.concatenate([np.argmax(Q[i:i+50] @ D.T, axis=1) for i in range(0,n_q,50)])''')
    ns=vars(r).copy()
    exec(source,ns)
    print(ns['run_7_100k_streamed_rerank']())
