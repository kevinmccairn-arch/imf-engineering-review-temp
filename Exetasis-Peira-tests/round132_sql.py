"""Run with NumPy and a Git checkout of Exetasis-Peira as first argument."""
import os,sys,tempfile,subprocess,json
from pathlib import Path
import numpy as np
rev="486acb3d560a21fbedd4356b3963d61ef6f6dde1"
with tempfile.TemporaryDirectory() as td:
    for f in ['research_round132_part2.py','research_round124.py','research_round132.py','manifold_v1.py','manifold_v2.py']:
        (Path(td)/f).write_bytes(subprocess.check_output(['git','-C',sys.argv[1],'show',rev+':'+f]))
    sys.path.insert(0,td)
    import research_round132 as r


    import research_round132_part2 as p, sqlite3
    original=p.unified_staged_worker
    class Found(Exception): pass
    def observe(*args,**kwargs):
        result=original(*args,**kwargs)
        if result['decision']=='accept':
            db=sqlite3.connect(args[2])
            try:
                for key,doc,fid,vid,record in db.execute('SELECT idempotency_key,doc_id,fid,vid,record_json FROM publications ORDER BY version'):
                    payload=json.loads(record)
                    if fid!=payload['fact_id']:
                        print('first mismatch',key,doc,'SQL fid',fid,'vid',vid,'JSON fact_id',payload['fact_id'],'prev_rev',payload['prev_rev'])
                        raise Found()
            finally: db.close()
        return result
    p.unified_staged_worker=observe
    try: p.run_4_unified_10k_trial()
    except Found: pass
    else: raise AssertionError('no mismatch')
