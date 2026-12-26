"""python round65_67_check.py PATH_TO_EXETASIS_CHECKOUT (NumPy required)."""
from pathlib import Path
import contextlib, hashlib, io, json, math, subprocess, sys, time
from typing import Any, Dict, List, Tuple
import numpy as np

def git(*args):
    return subprocess.check_output(["git","-C",sys.argv[1],*args])

def run(code, name):
    env = dict(globals())
    exec(code, env)
    with contextlib.redirect_stdout(io.StringIO()):
        return env[name]()
def check(a,b):
    if isinstance(b, dict):
        assert a.keys()==b.keys()
        for k in b:
            check(a[k],b[k])
    elif isinstance(b,list):
        assert len(a)==len(b)
        for x,y in zip(a,b):
            check(x,y)
    elif isinstance(b,float):
        np.testing.assert_allclose(a,b,atol=1e-8,rtol=1e-5)
    else:
        assert a==b


def edit(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)


parent="7a506dca7cacb60bf8985c25ca92f7e45601dcb4"
pins=[
("d2f8318e57b1be1e6fec715eb1331104b23ae706","45c9d7d4d40731c17d8be0dd24624ded4f57444265552d1d4a168d49b7c8768e","40c8043944ef42095fdbb5770de07bac1839a677011169a6cca64d865169561e"),
("cc49735b8e3372835f802e6ebde52a9eefc60632","81f484df3c6e01516fb3c726e04dc9535486d007e1c7706bc7c9c358ff67c8e5","b4fa6adfcbad15d7b1b9e7cb99888c114e089cd2170f7bab6d7fbfd81bc16306"),
("c10020543b94699add6f0b2ea440d990ff9e5ebf","9d28a077daf27d2f3fda27d828d9afc9d86ea5d83c951ac999e00c7982748d21","8ea15500813a2d03abebdfc5818d453f8392fe4babb4645ec069ec39193c9943")]
for n,(rev,digest,codehash) in enumerate(pins,65):
    def get(path):
        return git("show",rev+":"+path)
    base=f"runs_v3/research_round{n}/"
    raw=get(base+"results.json")
    j=json.loads(raw)
    script=get(f"research_round{n}.py")
    assert git("rev-parse",rev+"^").decode().strip()==parent==j["commit"]
    assert hashlib.sha256(raw).hexdigest()==get(base+"MANIFEST.sha256").decode().split()[0]==digest
    if hashlib.sha256(script).hexdigest()!=codehash or codehash!=j["script_sha256"]:
        raise ValueError("source mismatch")
    print(n,"verified parent, script, result and manifest",digest)
    parent=rev
    if n==66:
        continue
    src=script.decode()
    src=src[src.index("def _vmhwm" if n==65 else "def _norm_rows"):src.index("def main(")]
    functions={65:["run_q1_sybil_suppression","run_q2_lowrank_temporal_domains","run_q3_streaming_mad_abstention","run_q5_integrated_100k_stream"],
               67:["run_q2_causal_mixture_total_mem","run_q3_corrupted_provenance","run_q4_hybrid_blend_ablation"]}[n]
    for fn in functions:
        k,=[key for key in j if key.startswith(fn[4:7].upper())]
        a=run(src,fn)
        if fn.startswith("run_q5"):
            print("local stream",a)
            for metric in ("elapsed_s","throughput_steps_per_s","latency_p50_us","latency_p95_us","peak_rss_vmhwm_mib"):
                a.pop(metric)
                j[k].pop(metric)
        check(a,j[k])
        print(n,k,"matched deterministic fields")
print("Embedding runs reviewed from artifacts only")
q=j["Q1_biencoder_migration_minilm_bge"]
for table in q.values():
    if isinstance(table,dict) and "512" in table:
        for num,row in table.items():
            print("R67",num,"first-gold hits",[(k,round(v["R@1"]*80)) for k,v in row.items()])
# Observe actual coexistence of retained fit arrays and candidate.
s=edit(src,'Pc = np.eye(d) * 0.5;', '''Pc = np.eye(d) * 0.5
                peaks.append(sum(z.nbytes for z in [*F_c,*P_c,E_c,Fc,Pc,Xb,Yb]))
               ''')
peaks=[]
run(s,functions[0])
print("Q2 simultaneous F,P,E,Fc,Pc,Xb,Yb bytes",max(peaks))
# Compare the served mixture against a causal candidate inclusion policy.
s=edit(src,"errs.append(float(np.linalg.norm(y - y_hat)))",'''base_loss = float(np.sum((y-y_hat)**2))
        if state == "evaluating":
            w = math.exp(-float(np.clip(sum(ec_l)-sum(eb_l),-30,30)))
            y_hat=(y_hat + w*(Fc @ x))/(1+w)
        errs.append(float(np.linalg.norm(y - y_hat)))''')
s=edit(s,'w = math.exp(-float(np.clip(sum(ec_l)-sum(eb_l),-30,30)))','w = math.exp(-float(np.clip(sum(ec_l)-past_base,-30,30)))')
s=edit(s,'Pc = np.eye(d) * 0.5;', 'past_base = 0.0; Pc = np.eye(d) * 0.5;')
s=edit(s,"eb_l.append(float(np.min(inst)))","eb_l.append(float(np.min(inst))); past_base += base_loss")
pairs=[]
for i in range(20):
    pairs.append([run(edit(code,"67200",str(930000+i)),functions[0])["causal_mixture_err"] for code in (src,s)])
a=np.array(pairs)
print("Q2 20 new seeds original vs candidate serving only (same promotions)",a.mean(0), "wins",sum(a[:,1]<a[:,0]))
for noise in (.08,.25,.4,.6):
    s=edit(src,"0.08 * rng.normal(size=(12, d))",f"{noise} * rng.normal(size=(12, d))")
    s=edit(s,"32, 8, 16, 100","32, 8, 16, 500")
    print("Q3 noise",noise,run(s,functions[1])["clean_provenance"])
s=edit(src,"67400 + seed","940000 + seed").replace("67500 + seed","950000 + seed")
s=edit(s,"for seed in range(10):","for seed in range(50):")
s=edit(s,"sc = slr if w_lr is not None else 0.0","sc = slr")
s=edit(s,' and (m != "pure_delayed_lr" or w_lr is not None)',"")
s=edit(s,'return {"n_seeds": 10,','return {"raw":errs,"n_seeds": 50,')
out=run(s,functions[2])
errs=out.pop("raw")
print("Q4 matched startup",out)
for base in ("fixed_50_50","pure_delayed_lr"):
    delta=np.array(errs["adaptive_alpha"])-errs[base]
    boot=np.random.default_rng(677).choice(delta,size=(10000,50)).mean(1)
    print("Adaptive minus",base,"error",delta.mean(),"paired bootstrap 95%",np.quantile(boot,[.025,.975]),"wins",sum(delta<0))
