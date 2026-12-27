"""Run with NumPy and a Git checkout of Exetasis-Peira as first argument."""
import os,sys,tempfile,subprocess,json
from pathlib import Path
import numpy as np
rev="486acb3d560a21fbedd4356b3963d61ef6f6dde1"
with tempfile.TemporaryDirectory() as td:
    for f in ['research_round126.py','research_round132_part3.py','research_round124.py','research_round132.py','manifold_v1.py','manifold_v2.py']:
        (Path(td)/f).write_bytes(subprocess.check_output(['git','-C',sys.argv[1],'show',rev+':'+f]))
    src=(Path(td)/'research_round132_part3.py').read_text(encoding='utf8')
    (Path(td)/'research_round132_part3.py').write_text(src.replace('import resource\n',''),encoding='utf8')
    sys.path.insert(0,td)
    import research_round132 as r


    import research_round132_part3 as p, inspect
    src=inspect.getsource(p.run_6a_four_cut_crash_matrix)
    # Both waiters must hit the Windows lock before the owner exits.
    barrier="""deadline=time.monotonic()+15
    while not all(Path(ready_p+suffix).exists() for suffix in ('2','3')):
        if time.monotonic()>deadline: raise TimeoutError('missing waiter')
        time.sleep(.005)"""
    src=src.replace('time.sleep(0.03)',barrier)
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
    for num in ('2','3'):
        src=src.replace(f'c{num} = f"',f'c{num} = monitor(str(ready)+"{num}") + f"')
    src=src.replace('if rc1 == 73:',"""assert all(Path(str(ready)+i).exists() for i in ('2','3'))
                if rc1 == 73:""")
    exec(src,vars(p))
    print('Windows both waiters observed')
    result=p.run_6a_four_cut_crash_matrix()
    print(result)
    assert result['ok']
