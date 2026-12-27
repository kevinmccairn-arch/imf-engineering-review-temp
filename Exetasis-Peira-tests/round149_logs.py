"""Audit logged measurements, not new encoder runs. Pass a Git checkout."""
import sys, subprocess, gzip, hashlib, json
import numpy as np
def get(path):
    return subprocess.check_output(["git","-C",sys.argv[1],"show","60f6897a9904e443bc7c4dee0002f99470c97b61:runs_v3/research_round149_part3/"+path])
for line in get("MANIFEST.sha256").decode().splitlines():
    h,f=line.split()
    assert hashlib.sha256(get(f)).hexdigest()==h
    print(f,h)
for name,data in json.loads(get("results.json"))["corpora"].items():
    logs=json.loads(gzip.decompress(get(name+"_per_query.json.gz")))
    n=data["queries"]
    N=data["docs"]
    ids=[r["qid"] for r in logs["fp32_cold"]]
    assert n==len(ids)==len(set(ids))
    print(name,n,"distinct query IDs",N,"documents")
    assert len(logs)==6
    for key,rows in logs.items():
        method,phase=key.split("_")
        m=data["methods"][method][phase]
        assert ids==[r["qid"] for r in rows] and all(r["exact_top5"] for r in rows)
        c=np.array([r["cands"] for r in rows])
        lat=np.array([r["lat_ms"] for r in rows])
        assert np.isclose(c.mean(),m["mean_cands"]) and c.max()==m["max_cands"]
        pct=np.percentile(lat,[50,95,99])
        assert np.allclose(pct,[m["lat_ms_p"+str(i)] for i in (50,95,99)],rtol=0,atol=.000051)
        print(key,"mean/max",round(c.mean(),3),max(c),"ms p50/95/99",pct.round(4))
    warm=lambda method:np.array([r["lat_ms"] for r in logs[method+"_warm"]])
    print("INT8 faster warm than fp32 label / int4",*[int(sum(warm("int8")<warm(m))) for m in ("fp32","int4")])
    c=np.array([r["cands"] for r in logs["int4_warm"]])
    print("first10 / full INT4 fractions",c[:10].mean()/N,c.mean()/N)
    rng=np.random.default_rng(149600)
    for size in [10,50,100]:
        fractions=np.array([c[rng.choice(n,size,replace=False)].mean()/N for _ in range(10000)])
        print(size,"queries, INT8 choices / 10000",int(sum(fractions>.02)),"fraction p5/50/95",np.percentile(fractions,[5,50,95]).round(5))
