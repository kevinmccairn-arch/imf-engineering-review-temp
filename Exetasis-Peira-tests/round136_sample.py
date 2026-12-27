"""Run with NumPy and a Git checkout of Exetasis-Peira as first argument."""
import os,sys,tempfile,subprocess,json
from pathlib import Path
import numpy as np
rev="c7c521d70bfb246c370450c914f295b4396238db"
with tempfile.TemporaryDirectory() as td:
    for f in ['research_round126.py','round134_worker.py','round136_worker.py','research_round136_part3.py','research_round136.py','research_round134_part2.py','research_round124.py','research_round134.py','manifold_v1.py','manifold_v2.py']:
        (Path(td)/f).write_bytes(subprocess.check_output(['git','-C',sys.argv[1],'show',rev+':'+f]))
    sys.path.insert(0,td)
    import research_round134 as r

    import round136_worker as new, round134_worker as old

    import sqlite3
    import research_round136_part3 as p,inspect
    src=inspect.getsource(p.run_4_10k_randomized_sessions)
    src=src.replace('n_sessions = 10000','n_sessions = 100')
    src=src.replace('cur_rev = 0','cur_rev = 0\n            expected=np.zeros((4,4))\n            keys=set()')
    src=src.replace('cur_rev = trev','cur_rev = trev\n                    expected[0]+=d0\n                    keys.add(pid)')
    src=src.replace('if rf1["decision"] != "accept":','expected[1]+=d1\n                    keys.add(f"{sid}:f1")\n                    if rf1["decision"] != "accept":')
    src=src.replace('total_records += len(rows)', '''assert np.array_equal(expected,mv_r.mem)
            assert np.array_equal(expected.astype(np.float32),st_r._Y)
            assert set(st_r._committed_keys)==keys=={json.loads(row[-1])['prop_id'] for row in rows}
            assert len(rows)==len(keys)
            total_records += len(rows)''')
    exec(src.replace('10k randomized','100 randomized').replace('/10000 u95','/100 u95'),vars(p))
    print(p.run_4_10k_randomized_sessions())
