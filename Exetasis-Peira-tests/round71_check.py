"""python round71_check.py PATH_TO_EXETASIS_CHECKOUT (NumPy required)."""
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
        np.testing.assert_allclose(a,b,atol=1e-6,rtol=1e-5)
    else:
        assert a==b


def edit(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)


rev="63057030290967c63f550002ac11e572d8e899f8"
def get(path):
    return git("show",rev+":"+path)
base="runs_v3/research_round71/"
raw=get(base+"results.json")
j=json.loads(raw)
script=get("research_round71.py")
assert git("rev-parse",rev+"^").decode().strip()==j["commit"]=="41af56d391c204bf1459367783999be1076a6ce5"
assert hashlib.sha256(raw).hexdigest()==get(base+"MANIFEST.sha256").decode().split()[0]=="61444ef002efcc1a46c4df2057a71197a3034d6fd74f48c29f829ba38083e0e7"
if not hashlib.sha256(script).hexdigest()==j["script_sha256"]=="e98383351fe001bd26ed41cf1625e5388b2f37fbd4e1281b726e72c80507959a":
    raise ValueError("source mismatch")
print("Verified parent, source, manifest and results",hashlib.sha256(raw).hexdigest())
src=script.decode()
src=src[src.index("def _norm_rows"):src.index("def main(")]
f1="run_q1_provisional_rls_plus_rank"
f2="run_q2_independent_audit"
f4="run_q4_working_memory_rank_cap"
for fn,key in [(f1,"Q1_provisional_rls_plus_rank"),(f2,"Q2_independent_audit_consensus"),(f4,"Q4_working_memory_rank_cap")]:
    result=run(src,fn)
    check(result,j[key])
    print(key,"matched")
print("Q3 artifact only. No encoder rerun.")
for row in j["Q3_repeated_rolling_migration"]["sweep"]:
    print(row["f_mig"],"MRR wins",row["gz_mrr_wins_of_20"],"top-one delta",row["gz_r1_mean"]-row["uncal_r1_mean"])
# Charge the Q4 arrays at Q1 window refits, plus any concurrent provisional state.
s=src[:src.index("def run_q1_provisional_rls_plus_rank")]
s=edit(s,"            e_tot = ", """            if not promote_temp:
                arrays=[F0,cur_U,cur_V,Xw,Rw,D_hat,Ud,Sd,Vtd]
                if temp_active:
                    arrays.extend([F_temp,P_temp])
                peaks[use_provisional_rls].append(sum(a.nbytes for a in arrays))
            if promote_temp: events.append(t)
            e_tot = """)
s=edit(s,"    first_100 = ","    return errs\n    first_100 = ")
peaks={False:[],True:[]}
events=[]
def paired(code,seeds,length):
    env=dict(globals())
    exec(code,env)
    vals=np.array([[env["_run_q1_seed"](i,m) for m in (False,True)] for i in seeds])
    vals=vals.reshape(len(seeds),2,-1,length)
    for name,loss in [("all",vals),("startup",vals[:,:,:1,:100]),("switches",vals[:,:,1:,:100]),("late",vals[:,:,:,100:])]:
        a,b=loss.mean(axis=(2,3)).T
        print(name, "rank, combined, wins, CI delta",a.mean(),b.mean(),sum(b<a),env["_boot_ci_mean"](b-a))
print("Original")
paired(s,range(71100,71120),240)
print("Refit peaks baseline and combined",max(peaks[False]),max(peaks[True]),"promotion steps",events)
# Only disable promotion at 64 steps. Leave window refits and detector intact.
no_prom=edit(s,"temp_steps >= 64","temp_steps >= 100000")
print("Original, serving only until window refit")
paired(no_prom,range(71100,71120),240)
print("Disable promotion only at startup (first possible refit before t=96)")
paired(edit(s,"temp_steps >= 64","temp_steps >= 64 and t >= W_len"),range(71100,71120),240)
for length in (144,320):
    code=edit(s,"seg_len = 240",f"seg_len = {length}")
    code=edit(code,"    Xs, Ys = [], []","    rng.shuffle(true_ranks)\n    Xs, Ys = [], []")
    print("Shuffled fresh",length)
    paired(code,range(971000,971020),length)
    print("Shuffled serving only",length)
    paired(edit(code,"temp_steps >= 64","temp_steps >= 100000"),range(971000,971020),length)

# Audit allocation test. Generate an independent observation for every case,
# reveal it only when selected. The fallback is always the same no-audit estimator.
env=dict(globals())
exec(src,env)
rng=np.random.default_rng(971200)
for group in (12,14):
    for sigma in (.08,.60):
        data=[]
        for i in range(1000):
            tgt=rng.normal(size=32); tgt/=np.linalg.norm(tgt)
            bias=(.65 if i%2 else 0)*rng.normal(size=32)
            obs=tgt+np.vstack([bias+sigma*rng.normal(size=(group,32)),.30*rng.normal(size=(16-group,32))])
            _,a,b,flag=env["_two_means_split"](obs)
            before=(a+b)/2 if flag else obs.mean(0)
            audit=tgt+.20*rng.normal(size=32)
            nearest=min([a,b],key=lambda c:np.linalg.norm(c-audit))
            after=(audit+nearest)/2
            data.append([flag,np.sum((before-tgt)**2),np.sum((after-tgt)**2),np.sum((audit-tgt)**2)])
        flag,pre,post,direct=np.array(data).T
        targeted=np.where(flag,post,pre)
        # Exact expected loss of a uniformly sampled subset of the same size.
        random_loss=pre.mean()+flag.mean()*(post-pre).mean()
        print("Q2 group,noise,rate,no audit,targeted,random expectation,triggered audit alone,clean delta,biased delta",
              group,sigma,flag.mean(),pre.mean(),targeted.mean(),random_loss,np.where(flag,direct,pre).mean(),
              (targeted-pre)[::2].mean(),(targeted-pre)[1::2].mean())
