"""Run with NumPy and a Git checkout of Exetasis-Peira as first argument."""
import os,sys,tempfile,subprocess,json
from pathlib import Path
import numpy as np
rev="9030924a104629b4d09eb747bbe8118f9fa7cc2b"
with tempfile.TemporaryDirectory() as td:
    for f in ['research_round131_part3.py','research_round124.py','research_round131.py','manifold_v1.py','manifold_v2.py']:
        (Path(td)/f).write_bytes(subprocess.check_output(['git','-C',sys.argv[1],'show',rev+':'+f]))
    sys.path.insert(0,td)
    import research_round131 as r


    import research_round131_part3 as p
    # Observe the original SQL after each publication and stop at the first mismatch.
    original=p.PublicationJournal.record_once
    class Found(Exception): pass
    def observe(self,*args,**kwargs):
        result=original(self,*args,**kwargs)
        db=self._connect()
        try:
            rows=db.execute("SELECT idempotency_key, doc_id, fid, vid, version FROM publications ORDER BY version").fetchall()
        finally:
            db.close()
        if rows[-1][2]!=0:
            print('Part 3 writes index row 0 every time. SQL rows:',rows)
            raise Found()
        return result
    p.PublicationJournal.record_once=observe
    try: p.run_3_unselected_integrated_worker_trial()
    except Found: pass
    else: raise AssertionError('no mismatch')
