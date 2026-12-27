"""NumPy and local checkout required. Reuse the exact Round 122 query generator."""
import tempfile,sys,subprocess,tracemalloc
from pathlib import Path
import numpy as np
rev="b2ef00d0f706943c8c3a83ad85a384c12a125226"
with tempfile.TemporaryDirectory() as td:
    for f in ["manifold_v1","manifold_v2","research_round122","research_round122_part2"]:
        name=f+".py"
        (Path(td)/name).write_bytes(subprocess.check_output(["git","-C",sys.argv[1],"show",rev+":"+name]))
    sys.path.insert(0,td)
    import research_round122_part2 as r
    rng=np.random.default_rng(122800)
    N,d,n_q,chunk=100000,384,16,4096
    D=r._norm_rows(rng.normal(size=(N,d))).astype(np.float32)
    Q=r._norm_rows(D[:n_q]+0.35*rng.normal(size=(n_q,d))).astype(np.float32)
    exact=np.argmax(Q@D.T,axis=1)
    pk,sc=r._pack_int4(D)
    del D
    tracemalloc.start()
    best_sc=np.full(n_q,-1e9,dtype=np.float32)
    best_id=np.full(n_q,-1,dtype=np.int64)
    for start in range(0,N,chunk):
        end=min(N,start+chunk)
        blk=r._norm_rows(r._unpack_int4(pk[start:end],sc[start:end])).astype(np.float32)
        scs=Q@blk.T
        idx=np.argmax(scs,axis=1)
        val=scs[np.arange(n_q),idx]
        better=val>best_sc
        best_sc=np.where(better,val,best_sc)
        best_id=np.where(better,start+idx,best_id)
    _,peak=tracemalloc.get_traced_memory()
    tracemalloc.stop()
    print('bytes packed, traced extra, sum excluding query and process overhead',pk.nbytes+sc.nbytes,peak,pk.nbytes+sc.nbytes+peak)
    print('FP32',exact.tolist(),'streamed',best_id.tolist(),'agreement',sum(exact==best_id),'of',n_q)
    # Separate diagnostic, retaining all scores only to rank the reference winner.
    scores=np.hstack([Q@r._norm_rows(r._unpack_int4(pk[i:i+chunk],sc[i:i+chunk])).astype(np.float32).T for i in range(0,N,chunk)])
    assert np.array_equal(scores.argmax(1),best_id)
    ranks=1+np.sum(scores>scores[np.arange(n_q),exact,None],axis=1)
    print('FP32 winner ranks under INT4',ranks.tolist())
