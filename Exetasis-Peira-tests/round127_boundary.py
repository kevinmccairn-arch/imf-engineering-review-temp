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
    source=inspect.getsource(m.run_4_drifting_corr_null_2000)
    assert "Y = b_n[bids] + w_n" in source
    for beta in [0.,.14,.15,.16,.8,None]:
        ns=vars(m).copy()
        ref=source.replace("false_sessions","accepted_sessions").replace("false=","accepted=").replace("drifting null 2k","drifting sweep")
        if beta is None:
            beta=.15
            ref=ref.replace('127499','128499').replace('n_sessions = 2000','n_sessions = 10000')
        if beta>.15: ref=ref.replace('ok=', 'unused_null_check=').replace('"ok":','"unused_null_check":')
        source2=ref.replace('Y = b_n[bids] + w_n',f'Y = {beta} * X + b_n[bids] + w_n')
        exec(source2,ns)
        print('beta',beta,ns['run_4_drifting_corr_null_2000']())
