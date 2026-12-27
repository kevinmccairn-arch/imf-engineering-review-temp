"""Run on Windows AVX2+FMA hardware with checkout, Zig 0.13 executable and two BLAS threads."""
import sys, tempfile, subprocess, ctypes, _ctypes, json
from pathlib import Path
import numpy as np
def get(path):
    return subprocess.check_output(["git","-C",sys.argv[1],"show","9b17ded9ec1e2d1ea0fe6625489fcb85633c25e1:"+path])
for part in (3,4):
    data=json.loads(get(f"runs_v3/research_round150_part{part}/results.json"))
    print("Part",part)
    for cap in data["caps"]:
        blocks=data["summary"][cap]
        for method,m in blocks.items():
            runs=sorted([r for r in data["raw_runs"] if r["cap"]==cap and r["mode"]==method],key=lambda r:r["rep"])
            assert len(runs)==3 and all(r["agree"]==r["total_q"]==20 for r in runs)
            for metric in ["p50_ms","p95_ms"]:
                assert np.isclose(np.mean([r[metric] for r in runs]),m[metric+"_mean"])
            print(cap,method,"p50/p95",round(m["p50_ms_mean"],3),round(m["p95_ms_mean"],3),"p50 by rep",[round(r["p50_ms"],2) for r in runs])
assert np._core._multiarray_umath.__cpu_features__["AVX2"] and np._core._multiarray_umath.__cpu_features__["FMA3"]
with tempfile.TemporaryDirectory() as td:
    root=Path(td)
    for mod in ("research_round150_part4","manifold_v1","manifold_v2"):
        (root/(mod+".py")).write_bytes(get(mod+".py"))
    sys.path.insert(0,td)
    import research_round150_part4 as p
    from manifold_v1 import _norm_rows
    c=root/"scan.c"
    c.write_text(p._C_AVX2_SOURCE.replace("void fused","__declspec(dllexport) void fused"))
    dll=c.with_suffix(".dll")
    subprocess.check_call([sys.argv[2],"cc","-shared","-O3","-mavx2","-mfma",str(c),"-o",str(dll)])
    lib=ctypes.CDLL(str(dll))
    try:
        rng=np.random.default_rng(150600)
        N,d=100000,384
        centers=_norm_rows(rng.normal(size=(100,d)))
        assign=rng.integers(0,100,size=N)
        D=_norm_rows(centers[assign]+rng.normal(scale=.15,size=(N,d))).astype(np.float32)
        source_ids=rng.choice(N,size=20,replace=False)
        Q=_norm_rows(D[source_ids].astype(float)+rng.normal(scale=.05,size=(20,d))).astype(np.float32)
        U=_norm_rows(rng.normal(size=(20,d))).astype(np.float32)
        exact=np.vstack((Q,U)).astype(float)@D.astype(float).T
        print("source row wins",sum(exact[:20].argmax(axis=1)==source_ids))
        for bits in (4,8):
            fn=getattr(lib,f"fused_int{bits}_dot_f64_masked_avx2")
            fn.argtypes=[ctypes.c_void_p]*5+[ctypes.c_int64]*2+([ctypes.c_float] if bits==4 else [])
            fn.restype=None
            s=np.max(abs(D),axis=1)/(7. if bits==4 else 127.)
            codes=np.rint(D/s[:,None]).astype(np.int8)
            rad=np.empty(N)
            for j in range(0,N,5000):
                sl=slice(j,j+5000)
                rad[sl]=np.linalg.norm(D[sl].astype(float)-codes[sl]*s[sl,None],axis=1)+1e-5
            if bits==4:
                code=(codes+7).astype(np.uint8)
                codes=code[:,::2] | (code[:,1::2]<<4)
            h=np.empty(N)
            for label,queries,refs in [("source",Q,exact[:20]),("independent",U,exact[20:]),("source excluded",Q,exact[:20])]:
                wins=0
                counts=[]
                seeds_only=0
                for i,(q,r) in enumerate(zip(queries,refs)):
                    mask=np.ones(N,np.uint8)
                    if label=="source excluded": mask[source_ids[i]]=0
                    fn(codes.ctypes.data,s.ctypes.data,mask.ctypes.data,q.ctypes.data,h.ctypes.data,N,codes.shape[1],*([7.] if bits==4 else []))
                    seed=np.argpartition(-h,4)[:5]
                    B=r[seed].max()
                    norm=np.linalg.norm(q.astype(float))
                    ids=np.flatnonzero((mask==1)&(h+norm*rad>=B-1e-12*max(1.,abs(B),norm)))
                    ids=np.union1d(seed,ids)
                    counts.append(len(ids))
                    target=np.argmax(np.where(mask,r,-np.inf))
                    seeds_only+=int(target in seed)
                    wins+=int(ids[np.argmax(r[ids])]==target)
                print(bits,label,"seed wins",seeds_only,"bounded wins",wins,"mean/max candidates",np.mean(counts),max(counts))
    finally:
        _ctypes.FreeLibrary(lib._handle)
