"""Windows replay. Arguments are the Git checkout and Zig 0.13 executable."""
from pathlib import Path
import sys, inspect, subprocess, tempfile, ctypes, _ctypes, json
import numpy as np
def source(name):
    return subprocess.check_output(["git","-C",sys.argv[1],"show","7bd51b2cdbbd678396768da9a65b90b5d9597b57:"+name])
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    for name in ["round134_worker","round135_worker","round147_worker","research_round147","research_round145_part2","research_round126","research_round124","manifold_v1","manifold_v2"]:
        (root/(name+".py")).write_bytes(source(name+".py"))
    sys.path.insert(0,tmp)
    import research_round147 as p
    c=root/"masked.c"
    c.write_text(p._C_SOURCE.replace("void fused","__declspec(dllexport) void fused"))
    dll=c.with_suffix(".dll")
    subprocess.check_call([sys.argv[2],"cc","-shared","-O3",str(c),"-o",str(dll)])
    lib=ctypes.CDLL(str(dll))
    src=inspect.getsource(p.run_3_certified_masked_topk)
    src=src[:src.index("        c_path =")]+"        lib = winlib\n"+src[src.index("        fn = lib"):]
    env=dict(vars(p),winlib=lib)
    exec(src,env)
    src=src.replace("c_counts.append(len(cand))","c_counts.append(len(cand))\n                logs.append((d,i,len(cand),int(eligible.sum()),got16!=ref_top5))")
    def run(label,program):
        env["logs"]=[]
        exec(program,env)
        print(label)
        result=env["run_3_certified_masked_topk"]()
        for d in (32,384):
            rows=np.array([r for r in env["logs"] if r[0]==d])
            print(d,"candidates/eligible mean fraction",round(np.mean(rows[:,2]/rows[:,3]),5),"max",max(rows[:,2]),"fixed-16 misses",sum(rows[:,4]))
            if label=="R146 random": print("query IDs",rows[rows[:,4]==1,1].tolist())
        assert result["ok"]
    run("R147 clustered",src)
    # Reconstruct the exact R146 independent 10k workload and masks.
    start=src.index("            rng =")
    end=src.index("            pk, sc")
    random=src[:start]+"""
            gamma_d=(d*eps32)/(1.0-d*eps32)
            D=_norm_rows(np.random.default_rng(146400).normal(size=(N,d))).astype(np.float32)
            D[9]=D[4]
            D[12]=D[4]
            rng=np.random.default_rng(146600+N)
            masks=[]
            Q=[]
            for _ in range(n_q):
                masks.append((rng.random(N)>.2).astype(np.uint8))
                Q.append(rng.normal(size=d).astype(np.float32))
            Q=np.array(Q)
            raw_ref=Q.astype(float)@D.astype(float).T
"""+src[end:]
    random=random.replace("                q_i =", "                eligible=masks[i]\n                elig_bool=eligible.astype(bool)\n                q_i =")
    run("R146 random",random)
    for count in (0,4):
        try: run(f"eligible={count}",random.replace("eligible=masks[i]",f"eligible=(np.arange(N)<{count}).astype(np.uint8)"))
        except IndexError as exc: print("selector error",exc)
    _ctypes.FreeLibrary(lib._handle)
for r in json.loads(source("runs_v3/research_round147_part2/results.json"))["item_4_5rep_crossover"]["summary"]:
    a,b=r["direct_fp32_mmap"],r["fused_c_int4_pread"]
    print(r["cap"],"FP32/INT4 ratios of means, median and p95",*[round(a[k]/b[k],3) for k in ("p50_ms_mean","p95_ms_mean")])
