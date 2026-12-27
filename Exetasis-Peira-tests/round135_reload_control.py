"""Run with NumPy and a Git checkout of Exetasis-Peira as first argument."""
import os,sys,tempfile,subprocess,json
from pathlib import Path
import numpy as np
rev="789ae9f2a36e925d37682708ce87d0d5b9b3cb8c"
with tempfile.TemporaryDirectory() as td:
    for f in ['research_round126.py','round135_worker.py','research_round134_part2.py','research_round124.py','research_round134.py','manifold_v1.py','manifold_v2.py']:
        (Path(td)/f).write_bytes(subprocess.check_output(['git','-C',sys.argv[1],'show',rev+':'+f]))
    sys.path.insert(0,td)



    path=Path(td)/'research_round134_part2.py'
    path.write_bytes(path.read_bytes().replace(b'round134_worker',b'round135_worker').replace(b'unified_staged_worker_v134',b'unified_staged_worker_v135').replace(b'UnifiedStateStoreV134',b'UnifiedStateStoreV135').replace(b'import resource\n',b''))
    # Diagnostic variant only. Reload current memory after applying pending writes.
    worker=Path(td)/'round135_worker.py'
    text=worker.read_text(encoding="utf8")
    before="m_base = mv_check.mem[fact_id].copy()"
    assert text.count(before)==1
    worker.write_text(text.replace(before,"m_base = VersionedProvisionalMemoryV2.load_state(json.loads(Path(mem_p).read_text())).mem[fact_id].copy()"),encoding="utf8")
    import research_round134_part2 as p, inspect
    src=inspect.getsource(p.run_120_crashes_v134)
    barrier="""deadline=time.monotonic()+25
        while not all(Path({str(ready)!r}+i).exists() for i in ('2','3')):
            if time.monotonic()>deadline: raise TimeoutError('missing waiter')
            time.sleep(.005)"""
    src=src.replace('time.sleep(0.02)',barrier)
    def monitor(marker):
        return f"""
import msvcrt
from pathlib import Path
lock=msvcrt.locking
def check(*args):
    try: return lock(*args)
    except OSError as e:
        if e.errno not in (11,13,36): raise
        Path({marker!r}).touch()
        raise
msvcrt.locking=check
"""
    p.monitor=monitor


    src=src.replace('                p2 = subprocess.Popen',"""                c3=c2.replace("'p1',1,1,0", "'p2',0,2,1").replace("0.,1.,0.,0.", "1.,0.,0.,0.").replace("0.,0.3,0.,0.", "0.2,0.,0.,0.")
                p3=subprocess.Popen([sys.executable,'-B','-c',monitor(str(ready)+'3')+c3],env=env)
                c2=monitor(str(ready)+'2')+c2
                p2 = subprocess.Popen""")
    src=src.replace('if rc1 == 73:',"""assert p3.wait(timeout=30)==0 and all(Path(str(ready)+i).exists() for i in ('2','3'))
                if rc1 == 73:""")
    src=src.replace('len(rows) == 2','len(rows) == 3').replace('int(st._version) == 2','int(st._version) == 3')
    src=src.replace('mv.mem[0, 0]) - 0.30','mv.mem[0, 0]) - 0.50').replace('st._Y[0, 0]) == float(np.float32(0.30))','st._Y[0, 0]) == float(np.float32(0.50))')
    src=src.replace('if ok:',"""expected=np.zeros_like(mv.mem)
                expected[0,0]=.5
                expected[1,1]=.3
                assert np.array_equal(expected,mv.mem) and np.array_equal(expected.astype(np.float32),st._Y)
                assert sorted((row[0],row[1]) for row in rows)==[(0,1),(0,2),(1,1)]
                assert [row[1] for row in sorted(rows,key=lambda row:row[2]) if row[0]==0]==[1,2]
                if ok:""")
    from collections import Counter
    p.outcomes=Counter()
    src=src.replace('assert np.array_equal(expected,mv.mem) and np.array_equal(expected.astype(np.float32),st._Y)', '''outcomes[(cut,tuple(x[0] for x in sorted(rows,key=lambda row:row[2])),float(mv.mem[0,0]))]+=1
                ok = ok and np.array_equal(expected,mv.mem) and np.array_equal(expected.astype(np.float32),st._Y)''')
    exec(src,vars(p))
    print('Windows same-fact successor and independent writer both observed waiting')
    result=p.run_120_crashes_v134()
    print(result)
    for case,count in sorted(p.outcomes.items()): print(case,count)
