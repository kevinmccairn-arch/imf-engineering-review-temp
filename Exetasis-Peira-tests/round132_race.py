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


    import time
    child="""
import sys,os,time,numpy as np,research_round132 as r
from pathlib import Path
fid=int(sys.argv[1])
paths=sys.argv[2:]
root=Path(paths[0]).parent
if fid==0:
    put=r._UnifiedStageStore.put
    def pause(self,*args,**kwargs):
        put(self,*args,**kwargs)
        (root/'ready').touch()
        for i in range(3000):
            if (root/'resume').exists(): return
            time.sleep(.01)
        raise TimeoutError
    r._UnifiedStageStore.put=pause
ids=np.repeat(np.arange(32),2)
X=np.eye(4)[ids%4]
x=np.eye(4)[fid]
print('writer',fid,r.unified_staged_worker(*paths,'S','p'+str(fid),fid,1,0,x,.3*x,X,X,ids),flush=True)
"""
    files=[str(Path(td)/f) for f in ('led.db','stage.db','pub.db','idx.npz','mem.json')]
    r._init_ckpt(Path(files[3]),n_rows=4)
    Path(files[4]).write_text(json.dumps(r.VersionedProvisionalMemoryV2(np.zeros((4,4))).save_state()))
    def start(i):
        return subprocess.Popen([sys.executable,'-B','-c',child,str(i),*files],cwd=td,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    def collect(p):
        out=p.communicate(timeout=40)[0].decode()
        print('exit',p.returncode,out.splitlines()[-1])
    def state():
        mem=r.VersionedProvisionalMemoryV2.load_state(json.loads(Path(files[4]).read_text())).mem
        idx=r.ImmutableIndexStoreV2.load_checkpoint(files[3])
        print('memory',mem.diagonal(),'index',idx._Y.diagonal(),'journal',[e['prop_id'] for e in r.PublicationJournal(files[2],session_id='S').list_records()])
    a=start(0)
    for i in range(1000):
        if (Path(td)/'ready').exists(): break
        time.sleep(.01)
    assert (Path(td)/'ready').exists()
    collect(start(1))
    state()
    (Path(td)/'resume').touch()
    collect(a)
    state()
    collect(start(1))
    state()
