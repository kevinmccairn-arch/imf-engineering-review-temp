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
    import inspect,math,time,research_round127_part3 as m
    # Reuse upstream workloads and ridge fit. On held-out workloads score four
    # queries then use the selected algorithm for the remaining sixty.
    code=inspect.getsource(m._build_and_time_packed)
    code=code.replace('    t0 = time.perf_counter()', '    if seed>200000: return D,Q,D_pack,axes,c_min,order,offsets\n    t0 = time.perf_counter()')
    ns=vars(m).copy()
    exec(code,ns)
    build=ns['_build_and_time_packed']
    fit=inspect.getsource(m.run_6_learned_cost_selector).split('    test_rows =')[0]+'    return w'
    ns['_build_and_time_packed']=build
    exec(fit,ns)
    w=ns['run_6_learned_cost_selector']()
    print("weights",w)
    rows=[]
    for N in (4096,8192,16384):
        for sig in (.35,.45,.55,.65,.75,.85):
            D,Q,P,A,c,order,offsets=build(N,sig,227600+N+int(sig*100))
            def online(q):
                t=q@A.T
                bounds=np.where(t>=c,1.,t*c+np.sqrt(np.maximum(0.,(1.-t*t)*(1.-c*c))))+1e-6
                vis=0
                winners=[]
                for x,u in zip(q,bounds):
                    best=-np.inf
                    win=-1
                    for j in np.argsort(-u):
                        if u[j]<best: break
                        a,b=offsets[j:j+2]
                        scores=P[a:b]@x
                        vis+=b-a
                        h=scores.argmax()
                        if scores[h]>best or (scores[h]==best and order[a+h]<win):
                            win=order[a+h]
                            best=scores[h]
                    winners.append(win)
                return np.asarray(winners),vis
            def exact(q):
                return (q@D.T).argmax(1)
            def routed(q):
                head,v=online(q[:4])
                pick=w@np.array([1.,1-v/(4*N),math.log2(N/4096.)])>0
                return np.r_[head,online(q[4:])[0] if pick else exact(q[4:])],pick
            times=np.zeros((6,3))
            for rep in range(6):
                for i in np.roll([0,1,2],rep%3):
                    t=time.perf_counter()
                    if i==0: a=exact(Q)
                    if i==1: b,_=online(Q)
                    if i==2: z,pick=routed(Q)
                    times[rep,i]=1000*(time.perf_counter()-t)
                assert np.array_equal(a,b) and np.array_equal(a,z)
            rows.append(np.median(times,axis=0))
            print(N,sig,'packed route',bool(pick),'exact/packed/routed ms',rows[-1].round(3))
    print('p95 of 18 workload medians',np.percentile(rows,95,axis=0).round(3),'exact wins',sum(x[0]<x[1] for x in rows))
