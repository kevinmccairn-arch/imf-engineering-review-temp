"""Windows AVX512F host, NumPy, Exetasis-Peira checkout and path to Zig 0.13."""
import ast, ctypes, _ctypes, subprocess, sys, tempfile, json
from pathlib import Path
import numpy as np

def get(path):
    return subprocess.check_output(["git","-C",sys.argv[1],"show","79f7e09187dfcda304ce0e48da8608d865ecde00:"+path])

j=json.loads(get("runs_v3/research_round152/results.json"))
for cap,methods in j["summary"].items():
    for method,summary in methods.items():
        runs=sorted([x for x in j["raw_runs"] if x["mode"]==method and x["cap"]==cap],key=lambda x:x["rep"])
        assert len(runs)==3 and all(x["agree10"]==x["total_q"]==200 for x in runs)
        for metric in ["p50_ms","p95_ms"]:
            v=[x[metric] for x in runs]
            assert np.isclose(np.mean(v),summary[metric+"_mean"])
            print(cap,method,metric,np.round(v,3),"mean",round(np.mean(v),3))
assert np._core._multiarray_umath.__cpu_features__["AVX512F"]
source=next(ast.literal_eval(x.value) for x in ast.parse(get("research_round152.py")).body if isinstance(x,ast.Assign) and getattr(x.targets[0],"id","")=="_C_AVX512_SOURCE")
with tempfile.TemporaryDirectory() as td:
    c=Path(td)/"scan.c"
    c.write_text(source.replace("void fused","__declspec(dllexport) void fused"))
    dll=c.with_suffix(".dll")
    subprocess.check_call([sys.argv[2],"cc","-shared","-O3","-mavx512f","-mevex512","-mfma",str(c),"-o",str(dll)])
    lib=ctypes.CDLL(str(dll))
    for arch in ("avx2","avx512"):
        fn=getattr(lib,"fused_int8_dot_f64_masked_"+arch)
        fn.argtypes=[ctypes.c_void_p]*5+[ctypes.c_int64]*2
        fn.restype=None
        rng=np.random.default_rng(152053)
        for d in [30,384,386]:
            n=2048
            D=rng.normal(size=(n,d))
            D=(D/np.linalg.norm(D,axis=1,keepdims=True)).astype("f")
            D[1::2]=np.nextafter(D[::2],np.float32(0))
            sc=np.abs(D).max(axis=1)/127
            pk=np.rint(D/sc[:,None]).astype("b")
            dec=pk*sc[:,None]
            rad=np.linalg.norm(D.astype(float)-dec,axis=1)+1e-5
            out=np.empty(n)
            worst=0.
            for trial in range(100):
                mask=(rng.random(n)>.2).astype("B")
                ok=np.flatnonzero(mask)
                q=rng.normal(size=d)
                q=(q/np.linalg.norm(q)).astype("f")
                fn(*(x.ctypes.data for x in (pk,sc,mask,q,out)),n,d)
                assert (out[mask==0]==-1e300).all()
                worst=max(worst,np.max(abs(out[ok]-dec[ok].astype(float)@q)))
                ref=D.astype(float)@q
                seeds=np.argpartition(-out,9)[:10]
                idx=np.union1d(seeds,np.flatnonzero(out+np.linalg.norm(q.astype(float))*rad>=min(ref[seeds])-1e-12))
                def order(rows): return rows[np.lexsort((rows,-ref[rows]))[:10]]
                assert np.array_equal(order(idx),order(ok))
            print(arch,d,"100/100 ordered top ten, max score error vs decoded",worst)
    _ctypes.FreeLibrary(lib._handle)
