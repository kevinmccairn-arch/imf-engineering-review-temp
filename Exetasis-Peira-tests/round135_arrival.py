"""Run with NumPy and a Git checkout of Exetasis-Peira as first argument."""
import os,sys,tempfile,subprocess,json
from pathlib import Path
import numpy as np
rev="789ae9f2a36e925d37682708ce87d0d5b9b3cb8c"
with tempfile.TemporaryDirectory() as td:
    for f in ['research_round126.py','round134_worker.py','round135_worker.py','research_round135_part2.py','research_round135.py','research_round134_part2.py','research_round124.py','research_round134.py','manifold_v1.py','manifold_v2.py']:
        (Path(td)/f).write_bytes(subprocess.check_output(['git','-C',sys.argv[1],'show',rev+':'+f]))
    sys.path.insert(0,td)
    import research_round134 as r

    import round135_worker as new, round134_worker as old

    import sqlite3
    ids=np.repeat(np.arange(32),2)
    X=np.eye(4)[ids%4]
    x=np.eye(4)[0]
    # Complete batch zero after 1..8. Keep the two observations per ID in order.
    order=np.r_[2:18,0:2,18:64]
    rng=np.random.default_rng(132400)
    from collections import Counter
    stats=Counter()
    for i in range(1000):
        sid=f'S{i}'
        with tempfile.TemporaryDirectory(dir=td) as sub:
            a=[str(Path(sub)/f) for f in ('led.db','stg.db','pub.db','idx.npz','mem.json')]
            r._init_ckpt(Path(a[3]),n_rows=4)
            M=np.zeros((4,4))
            Path(a[4]).write_text(json.dumps(r.VersionedProvisionalMemoryV2(M.copy()).save_state()))
            expected=[]
            rev=0
            bad=False
            def reload():
                return r.VersionedProvisionalMemoryV2.load_state(json.loads(Path(a[4]).read_text())).mem
            for j,off in enumerate((.8,.15,0.),1):
                truth=M[0]+off*x
                Y=X@np.diag(truth)+rng.normal(0,.125,(32,4))[ids]+rng.normal(0,.25*np.sqrt(.75),(64,4))
                key=f'p{j}'
                target=rev+(2 if j==2 else 1)
                def call(n):
                    k=order[:2*n]
                    return new.unified_staged_worker_v135(*a,sid,key,0,target,rev,x,.3*x,X[k],Y[k],ids[k])['decision']
                for n in (8,16,32):
                    d=call(n)
                    if n==8 and j==2 and i%10==0:
                        v=np.eye(4)[1]
                        obj=new.unified_staged_worker_v135(*a,sid,'other',1,1,0,v,.3*v,X,X,ids)
                        assert obj['decision']=='accept'
                        M[1]=.3*v
                        expected.append(('other',1,1))
                    if d!='awaiting_evidence': break
                assert call(32)==d
                actual=reload()
                if d=='accept':
                    change=np.sum((actual[0]-truth)**2)-np.sum((M[0]-truth)**2)
                    stats['harm' if change>1e-12 else 'useful' if change< -1e-12 else 'neutral']+=1
                    bad |= bool(change>=-1e-12)
                    M[0]+=.3*x
                    rev=target
                    expected.append((key,0,rev))
                else: stats[d]+=1
                assert np.array_equal(actual,M)
            stats['non_improving_sessions']+=int(bad)
            st=r.ImmutableIndexStoreV2.load_checkpoint(a[3])
            assert np.array_equal(st._Y,M.astype(np.float32))
            db=sqlite3.connect(a[2])
            rows=db.execute('SELECT idempotency_key,fid,vid,version,payload_hash,record_json FROM publications ORDER BY version').fetchall()
            db.close()
            assert len(rows)==st._version==len(st._committed_keys)==len(expected)
            for key,fid,vid,ver,ph,payload in rows:
                rec=json.loads(payload)
                assert (key,fid,vid) in expected and st._committed_keys[key]==(ver,ph)
                assert (rec['fact_id'],rec['next_rev'],rec['session_id'],rec['ver'])==(fid,vid,sid,ver)
            stats['records']+=len(rows)
            if (i+1)%200==0: print('sessions',i+1,dict(stats))
