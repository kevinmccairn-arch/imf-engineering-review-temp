"""Run with NumPy and a Git checkout of Exetasis-Peira as first argument."""
import os,sys,tempfile,subprocess,json
from pathlib import Path
import numpy as np
rev="833d58afe2c0668d3cbdb2ee0b2c597df166195c"
with tempfile.TemporaryDirectory() as td:
    for f in ['research_round126.py','research_round126_part2.py','research_round124.py','manifold_v1.py','manifold_v2.py']:
        (Path(td)/f).write_bytes(subprocess.check_output(['git','-C',sys.argv[1],'show',rev+':'+f]))
    file=Path(td)/'research_round126_part2.py'
    src=file.read_text(encoding='utf8')
    src=src.replace('ver, _ = s.snapshot_and_score','ver, score = s.snapshot_and_score').replace('assert ver >= 0','''assert 0 <= ver <= 102
                        expected=np.zeros((4,105),dtype=np.float32)
                        if ver: expected[0,0]=.3 if ver==1 else .51
                        for j in range(2,ver): expected[j%4,j]=.3
                        assert np.array_equal(score,expected)''')
    src=src.replace('s = ImmutableIndexStoreV2.load_checkpoint(ckpt)', '''from manifold_v2 import _cross_process_file_lock
                        with _cross_process_file_lock(Path(ckpt+'.tx')):
                            s = ImmutableIndexStoreV2.load_checkpoint(ckpt)''')
    src=src.replace('except Exception:', 'except Exception as ex:\n                        print(type(ex).__name__,str(ex))')
    file.write_text(src,encoding='utf8')
    sys.path.insert(0,td)
    import research_round126_part2 as r
    for i in range(2):
        result=r.run_7_complete_lifecycle_parity()
        print(result)
        assert result['ok'] and min(result['reader_counts'])>0
