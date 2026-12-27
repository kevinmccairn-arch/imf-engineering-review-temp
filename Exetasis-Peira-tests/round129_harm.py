"""Run with NumPy and a Git checkout of Exetasis-Peira as first argument."""
import os,sys,tempfile,subprocess,json
from pathlib import Path
import numpy as np
rev="89b22d89f33b55d303c53e3d4deb59d7b612289e"
with tempfile.TemporaryDirectory() as td:
    for f in ['research_round128_part2.py','research_round126.py','research_round126_part2.py','research_round124.py','manifold_v1.py','manifold_v2.py']:
        (Path(td)/f).write_bytes(subprocess.check_output(['git','-C',sys.argv[1],'show',rev+':'+f]))
    sys.path.insert(0,td)
    import research_round124 as r


    rng=np.random.default_rng(129200)
    bids=np.repeat(np.arange(8),2)
    X=np.eye(4)[bids%4]
    q=np.eye(4)[0]
    counts=np.zeros(3,int)
    n=0
    for i in range(10000):
        m=0.
        cases=[]
        for j,offset in enumerate([.80,.15,0.],1):
            truth=m+offset
            Y=X@np.diag([truth,0.,0.,0.])+rng.normal(0,.125,(8,4))[bids]+rng.normal(0,.25*np.sqrt(.75),(16,4))
            d=r.verify_probe_only_interval_bound(q,m*q,.3*q,X,Y,bids,alpha=.05/(j*(j+1)),max_evals=200,two_sided_bound=True)[0]
            cases.append((m,truth,Y,d))
            if d=='accept': m+=.3
        if all(c[3]!='accept' for c in cases[1:]): continue
        n+=1
        root=Path(td)/str(i)
        root.mkdir()
        led,dec,pub,ck,mem=[str(root/f) for f in ('led.db','dec.db','pub.db','idx.npz','mem.json')]
        r._init_ckpt(Path(ck),n_rows=8)
        Path(mem).write_text(json.dumps(r.VersionedProvisionalMemoryV2(np.zeros((8,4))).save_state()))
        for j,(old,truth,Y,d) in enumerate(cases,1):
            rec=r._worker_v124(led,dec,pub,ck,mem,'S',f'f0:v{j}',0,j,((old+1)*q).tolist(),X.tolist(),Y.tolist(),bids.tolist(),q.tolist(),max_evals=200)
            assert rec['decision']==d,(i,j,rec,d)
            M=r.VersionedProvisionalMemoryV2.load_state(json.loads(Path(mem).read_text())).mem
            index=r.ImmutableIndexStoreV2.load_checkpoint(ck)._Y
            assert np.allclose(M,index)
            if d=='accept':
                change=(M[0,0]-truth)**2-(old-truth)**2
                counts[int(change>1e-12)*2+int(abs(change)<=1e-12)]+=1
                if change>1e-12: print('strict loss session (zero based)',i,'proposal',j,'before',old,'truth',truth,'persisted',M[0,0],'index',index[0,0],'loss change',change)
    print('selected sessions',n,'published useful / neutral / harmful',counts)
    assert n==94 and counts.tolist()==[87,93,1]
