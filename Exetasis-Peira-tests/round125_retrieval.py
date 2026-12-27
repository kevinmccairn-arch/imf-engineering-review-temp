"""Run with NumPy and a Git checkout of Exetasis-Peira as first argument."""
import os,sys,tempfile,subprocess,json
from pathlib import Path
import numpy as np
rev="ee4d1f001346907d52a3ae85b52fa2b8f1a2c8ab"
with tempfile.TemporaryDirectory() as td:
    for f in ['research_round125_part2.py','research_round124.py','manifold_v1.py','manifold_v2.py']:
        (Path(td)/f).write_bytes(subprocess.check_output(['git','-C',sys.argv[1],'show',rev+':'+f]))
    sys.path.insert(0,td)
    import research_round125_part2 as r
    import inspect
    source=inspect.getsource(r.run_5_adaptive_100k_rerank)
    source=source.replace('384, 200, 4096','384, 1000, 4096').replace('200q','1000q').replace('/200','/1000')
    source=source.replace('fp32_top1 = np.argmax(Q @ D.T, axis=1)', 'fp32_top1 = np.concatenate([np.argmax(Q[i:i+50] @ D.T, axis=1) for i in range(0,n_q,50)])')
    for seed in (125700,126700,126701):
        ns=vars(r).copy()
        exec(source.replace('125700',str(seed)),ns)
        print('seed',seed)
        result=ns['run_5_adaptive_100k_rerank']()
        print('mean rows',8+24*result['adaptive_8_or_32']['expanded_to_32']/1000,'scan ms',result['scan_ms'])
