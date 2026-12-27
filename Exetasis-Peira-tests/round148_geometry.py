"""Run with the Exetasis-Peira checkout as first argument, NumPy and OPENBLAS_NUM_THREADS=2."""
from pathlib import Path
import sys, subprocess, tempfile, inspect, json
import numpy as np
rev="9ae19c8e544c3ae0eb12a2d1e61836946503600a"
def source(path):
    return subprocess.check_output(["git","-C",sys.argv[1],"show",rev+":"+path])
with tempfile.TemporaryDirectory() as td:
    for name in ("research_round148_part2","research_round126","research_round124","manifold_v1","manifold_v2"):
        Path(td,name+".py").write_bytes(source(name+".py"))
    sys.path.insert(0,td)
    import research_round148_part2 as p
    # Preserve the selector and change only the reference to cast before multiplication.
    code=inspect.getsource(p._eval_cert_top5)
    code=code.replace("(Q @ D.T).astype(np.float64)","Q.astype(np.float64) @ D.astype(np.float64).T")
    code=code.replace("        c_cnts.append", """        ordered=np.sort(raw[i])[::-1]
        gap=ordered[4]-ordered[100]
        outside=np.argsort(-raw[i],kind="stable")[100:]
        sufficient=cut>np.max(raw[i,outside]+2*rad[outside])
        spill=bool(np.any(upper[outside]>=cut))
        events.append((gap,2*r64.mean(),spill,sufficient,len(cand)))
        c_cnts.append""")
    events=[]
    env=dict(vars(p),events=events)
    exec(code,env)
    d,N,nq=384,10000,50
    eps=np.finfo(np.float32).eps.item()/2
    gamma=d*eps/(1-d*eps)
    total=0
    print("sigma bits meanGap5-101 twiceMeanR candidates aboveRule spill aboveRuleAndSpill sufficient sufficientAndSpill top5")
    for sig in (.01,.05,.058,.06,.062,.065,.07,.08,.10,.2,None):
        rg=np.random.default_rng(148500)
        if sig is None:
            D=p._norm_rows(rg.normal(size=(N,d))).astype(np.float32)
        else:
            centers=p._norm_rows(rg.normal(size=(100,d))).astype(np.float32)
            D=p._norm_rows(centers[np.arange(N)%100]+sig*rg.normal(size=(N,d))).astype(np.float32)
        Q=p._norm_rows(D[:nq]+.02*rg.normal(size=(nq,d))).astype(np.float32)
        hat4=p._norm_rows(p._unpack_int4(*p._pack_int4(D))).astype(np.float32)
        for bits,hat in [(4,hat4),(8,p._quant_int8(D)[2])]:
            events.clear()
            out=env["_eval_cert_top5"](D,hat,Q,eps,gamma)
            gap,r2,spill,suff,count=np.array(events).T
            print(sig,bits,round(gap.mean(),4),round(r2.mean(),4),count.mean(),sum(gap>r2),int(sum(spill)),int(sum((gap>r2)*spill)),int(sum(suff)),int(sum(suff*spill)),out["exact_top5"])
            total+=int(out["exact_top5"].split("/")[0])
    print("FP64 matches",total,"of",22*nq)
    a,b=2129.02,7.28
    print("isotropic payload bytes: packed codes plus candidate vector reads only",*[int(N*d*bits/8+c*d*4) for bits,c in [(4,a),(8,b)]])
