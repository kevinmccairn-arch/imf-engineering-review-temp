"""Windows replay. Arguments are the Git checkout and Zig 0.13 executable."""
from pathlib import Path
import sys, inspect, subprocess, tempfile, ctypes, _ctypes, json
import numpy as np
def source(name):
    return subprocess.check_output(["git","-C",sys.argv[1],"show","d1d25895db2e1bcb71da109dc4c0240085fabe86:"+name])
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    for name in ["research_round146_part2","research_round145_part2","research_round126","research_round124","manifold_v1","manifold_v2"]:
        (root/(name+".py")).write_bytes(source(name+".py"))
    sys.path.insert(0,tmp)
    import research_round146_part2 as p
    c=root/"masked.c"
    c.write_text(p._C_SOURCE.replace("void fused","__declspec(dllexport) void fused"))
    dll=c.with_suffix(".dll")
    subprocess.check_call([sys.argv[2],"cc","-shared","-O3",str(c),"-o",str(dll)])
    lib=ctypes.CDLL(str(dll))
    src=inspect.getsource(p._run_4_actual_masked_c_edges)
    src=src[:src.index("        c_path =")]+"        lib = winlib\n"+src[src.index("        fn = lib"):]
    env=dict(vars(p),winlib=lib)
    exec(src,env)
    assert env["_run_4_actual_masked_c_edges"]()["ok"]
    # Keep Nick's C call and selector. Capture scores for an independent reranker.
    src=src[:src.index("        r_all =")]+"        return D,_query\n"
    src=src.replace("16, 32","size, dim").replace("scores = out[elig_idx]","logs.append(out.copy())\n            scores = out[elig_idx]")
    for size,dim in [(17,32),(32,32),(10000,32),(10000,384)]:
        env.update(dim=dim,size=size,logs=[])
        exec(src,env)
        D,query=env["_run_4_actual_masked_c_edges"]()
        rng=np.random.default_rng(146600+size)
        for m in range(6):
            mask=np.arange(size)<m
            for k in [1,4,5,16]:
                assert query(mask,np.zeros(dim),k)==list(range(min(k,m)))
        print(size,dim,"sparse zero-query controls 24/24")
        wins=np.zeros(3,int)
        for i in range(100):
            mask=rng.random(size)>.2
            q=rng.normal(size=dim).astype(np.float32)
            got=query(mask,q,5)
            eligible=np.flatnonzero(mask)
            def exact(idx):
                scores=D[idx].astype(float)@q.astype(float)
                return idx[np.lexsort((idx,-scores))[:5]].tolist()
            ref=exact(eligible)
            h=env["logs"][-1]
            shortlist=eligible[np.lexsort((eligible,-h[eligible]))[:16]]
            wins += [got[0]==ref[0],got==ref,exact(shortlist)==ref]
        print(size,dim,"100 random queries, raw top1, ordered top5, reranked16 top5",wins.tolist(),"total C calls",len(env["logs"]))
    _ctypes.FreeLibrary(lib._handle)
for n in [145,146]:
    data=json.loads(source(f"runs_v3/research_round{n}_part2/results.json"))
    s=next(v for k,v in data.items() if k.startswith("item_5"))
    for cap in ("160M","176M","256M"):
        rows=sorted([r for r in s["rows"] if r["memory_max"]==cap],key=lambda r:r["mode"])
        if rows:
            print(n,cap,"FP32 reads MB",rows[0]["read_bytes_MB"],"p95 FP32/INT4 ms",*[round(r["p95_ms"],2) for r in rows])
