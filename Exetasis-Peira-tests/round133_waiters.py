"""Run with NumPy and a Git checkout of Exetasis-Peira as first argument."""
import os,sys,tempfile,subprocess,json
from pathlib import Path
import numpy as np
rev="4e6076cff883fcd8b4bd1190ad9dfd65d32dd06e"
with tempfile.TemporaryDirectory() as td:
    for f in ['round133_worker.py','research_round133_part2.py','research_round124.py','research_round133.py','manifold_v1.py','manifold_v2.py']:
        (Path(td)/f).write_bytes(subprocess.check_output(['git','-C',sys.argv[1],'show',rev+':'+f]))
    sys.path.insert(0,td)
    import research_round133 as r


    import research_round133_part2 as p, inspect
    src=inspect.getsource(p.run_120_crashes_unified_worker)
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

    src=src.replace('                p2 = subprocess.Popen',"""                c3=c2.replace("'p1', 1,", "'p2', 2,").replace("0.,1.,0.,0.", "0.,0.,1.,0.").replace("0.,0.3,0.,0.", "0.,0.,0.3,0.")
                p3=subprocess.Popen([sys.executable,'-B','-c',monitor(str(ready)+'3')+c3],env=env)
                c2=monitor(str(ready)+'2')+c2
                p2 = subprocess.Popen""")
    src=src.replace('if rc1 == 73:',"""assert p3.wait(timeout=30)==0 and all(Path(str(ready)+i).exists() for i in ('2','3'))
                if rc1 == 73:""")
    src=src.replace('len(rows) == 2','len(rows) == 3').replace('int(st._version) == 2','int(st._version) == 3')
    src=src.replace('if ok:',"""expected=np.zeros_like(mv.mem)
                expected[:3]=.3*np.eye(4)[:3]
                assert np.array_equal(expected,mv.mem) and np.array_equal(expected.astype(np.float32),st._Y)
                assert sorted(row[2] for row in rows)==[0,1,2]
                if ok:""")
    exec(src,vars(p))
    print('Windows three writers with two confirmed waiters')
    result=p.run_120_crashes_unified_worker()
    print(result)
    assert result['ok']
