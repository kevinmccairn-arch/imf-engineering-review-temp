"""Windows AVX512F host, NumPy, Exetasis-Peira checkout and path to Zig 0.13."""
import ast, ctypes, _ctypes, subprocess, sys, tempfile, json
from pathlib import Path
import numpy as np

def get(path):
    return subprocess.check_output(["git","-C",sys.argv[1],"show","e158f64f01e9f9af4c15c8b72a792746cf7326ae:"+path])

j=json.loads(get("runs_v3/research_round155_part2/results.json"))
for cap,methods in [("128MiB",j["item_4_128m_10reps_1000q"])]:
    for method,summary in methods.items():
        runs=sorted([x for x in j["raw_runs"] if x["mode"]==method],key=lambda x:x["rep"])
        assert len(runs)==10 and all(x["agree10"]==x["total_q"]==1000 for x in runs)
        for metric in ["p50_ms","p95_ms","p99_ms"]:
            v=[x[metric] for x in runs]
            assert np.isclose(np.mean(v),summary[metric+"_mean"])
            print(cap,method,metric,np.round(v,3),"mean",round(np.mean(v),3))
assert np._core._multiarray_umath.__cpu_features__["AVX512F"]
source=next(ast.literal_eval(x.value) for x in ast.parse(get("research_round152.py")).body if isinstance(x,ast.Assign) and getattr(x.targets[0],"id","")=="_C_AVX512_SOURCE")
source+=next(ast.literal_eval(x.value.right) for x in ast.parse(get("research_round154_part2.py")).body if isinstance(x,ast.Assign) and getattr(x.targets[0],"id","")=="_C_AVX512_BOTH")
with tempfile.TemporaryDirectory() as td:
    c=Path(td)/"scan.c"
    c.write_text(source.replace("void fused","__declspec(dllexport) void fused"))
    dll=c.with_suffix(".dll")
    subprocess.check_call([sys.argv[2],"cc","-shared","-O3","-mavx512f","-mevex512","-mfma",str(c),"-o",str(dll)])
    lib=ctypes.CDLL(str(dll))
    for arch in ("avx2","avx512","int4"):
        fn=lib.fused_int4_dot_f64_masked_avx512 if arch=="int4" else getattr(lib,"fused_int8_dot_f64_masked_"+arch)
        fn.argtypes=[ctypes.c_void_p]*5+[ctypes.c_int64]*2+([ctypes.c_float] if arch=="int4" else [])
        fn.restype=None
        import itertools
        if arch=="avx2":
            for metric in ("p50_ms","p95_ms","p99_ms"):
                def times(part):
                    return np.array([r[metric] for r in sorted(j["raw_runs"],key=lambda r:r["rep"]) if part in r["mode"]])
                delta=times("512_int8")-times("avx2")
                means=np.random.default_rng(154).choice(delta,(50000,10)).mean(axis=1)
                print(metric,"512-2 wins",sum(delta<0),"of 10, bootstrap 50000",np.percentile(means,[2.5,97.5]))
            sys.path.insert(0,td)
            for mod in ("round155_worker","manifold_v1","manifold_v2","research_round124","research_round126","round136_worker","round134_worker","round135_worker"):
                (Path(td)/(mod+".py")).write_bytes(get(mod+".py"))
            from round155_worker import unified_bounded_eligible_topk_v150 as select
        rng=np.random.default_rng(153900)
        n,d=1024,384
        D=rng.normal(size=(n,d))
        D=(D/np.linalg.norm(D,axis=1,keepdims=True)).astype("f")
        D[:12]=D[0]
        sc=np.abs(D).max(axis=1)/(7 if arch=="int4" else 127)
        pk=np.rint(D/sc[:,None]).astype("b")
        dec=pk.astype(float)*sc[:,None]
        if arch=="int4":
            b=(pk+7).astype("B")
            pk=np.ascontiguousarray(b[:,::2]|(b[:,1::2]<<4))
        u=2**-24
        rad=np.linalg.norm(D.astype(float)-dec,axis=1)+(d*u/(1-d*u)+u)*np.linalg.norm(dec.astype(float),axis=1)
        out=np.empty(n)
        worst=0
        for ne in (0,1,3,5,6,7,8,9,12,1024):
            for trial in range(30):
                mask=np.zeros(n,dtype="B")
                mask[np.arange(ne) if trial==0 else rng.choice(n,ne,replace=False)]=1
                q=rng.normal(size=d)
                q=D[0] if trial==0 else (q/np.linalg.norm(q)).astype("f")
                q=q*np.float32([.1,1.,3.7,100.][trial%4])
                fn(*(x.ctypes.data for x in (pk,sc,mask,q,out)),n,*((d//2,7.) if arch=="int4" else (d,)))
                ok=np.flatnonzero(mask)
                if ne: worst=max(worst,np.max(abs(out[ok]-dec[ok].astype(float)@q)))
                got,count,path=select(out,rad,q.astype(float),lambda ids:D[ids],mask,5,8)
                expected=sorted(ok,key=lambda i:(-float(D[i].astype(float)@q),i))[:5]
                assert np.array_equal(got,expected),(arch,ne,trial,got,expected)
        print(arch,"300/300 ordered top five, worst absolute decoded error",worst)
    _ctypes.FreeLibrary(lib._handle)
