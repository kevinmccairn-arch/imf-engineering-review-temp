"""Run with NumPy and a Git checkout of Exetasis-Peira as first argument."""
import os,sys,tempfile,subprocess,json
from pathlib import Path
import numpy as np
rev="6ced645505355877c9ee051289bcfa37cb260a05"
with tempfile.TemporaryDirectory() as td:
    for f in ['research_round123.py','manifold_v1.py','manifold_v2.py']:
        (Path(td)/f).write_bytes(subprocess.check_output(['git','-C',sys.argv[1],'show',rev+':'+f]))
    sys.path.insert(0,td)
    import research_round123 as r
    X=np.eye(4)[np.repeat(np.arange(8)%4,2)]
    q=[1.,0.,0.,0.]
    import inspect
    src=inspect.getsource(r.run_6_7_crossover_and_routing)
    src=src.replace('123600','124600')
    start=src.index('    cells =')
    end=src.index('    out:',start)
    src=src[:start]+'    cells = [(v,v) for v in [.68,.70,.72,.73,.74,.75,.76,.77,.78]]'+chr(10)+src[end:]
    # Rotate order by seed to reduce timing bias. Keep original implementations.
    start=src.index('            t0 =')
    end=src.index('            assert',start)
    src=src[:start]+"""            times={}
            for i in np.roll([0,1,2], seed%3):
                tick=time.perf_counter()
                if i==0: got_on,vis=_online()
                if i==1: got_bl=np.argmax(Q@D_flat.T,axis=1)
                if i==2: got_rt,route,esk=_routed()
                times[i]=1000*(time.perf_counter()-tick)
            ms_on,ms_bl,ms_rt=(times[0],times[1],times[2])
"""+src[end:]
    ns=vars(r).copy()
    exec(src,ns)
    ns["run_6_7_crossover_and_routing"]()
