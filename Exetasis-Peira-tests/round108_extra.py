"""Run with NumPy and a Git checkout of Exetasis-Peira as the first argument."""
import contextlib, hashlib, io, json, os, subprocess, sys, tempfile, types, unittest
from pathlib import Path
import numpy as np

def compare(a,b):
    if isinstance(b,dict):
        assert a.keys()==b.keys()
        for k in b:
            compare(a[k],b[k])
    elif isinstance(b,list):
        assert len(a)==len(b)
        for x,y in zip(a,b):
            compare(x,y)
    elif isinstance(b,float):
        np.testing.assert_allclose(a,b,rtol=1e-5,atol=1e-6)
    else:
        assert a==b,(a,b)

def git(*args):
    return subprocess.check_output(["git","-C",sys.argv[1],*args])

def get(path):
    return git("show",rev+":"+path)

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def execute(s):
    sys.modules["review"]=types.ModuleType("review")
    env=vars(sys.modules["review"])
    env["__file__"]=__file__
    exec(s,env)
    return env

parent="703759e1a3d1005a126c8a135f2573f15365e5a3"
rev="6a2a219d88b30aac19fdfa3bb3554c345657949a"
expected="2bb396182359056ffee7df590bf174a4ee6f3971e5f9a550975b16a9fa79d98c"
n=108
base=f"runs_v3/research_round{n}/"
raw=get(base+"results.json")
j=json.loads(raw)
script=get(f"research_round{n}.py")
assert git("rev-parse",rev+"^").decode().strip()==j["commit"]==parent
parent=rev
assert digest(raw)==expected==get(base+"MANIFEST.sha256").decode().split()[0]
assert digest(script)==j["script_sha256"]
print(n,"verified parent, manifest, script and result")
for name in ["manifold_v1","manifold_v2"]:
    mod=types.ModuleType(name)
    sys.modules[name]=mod
    exec(get(name+".py"),mod.__dict__)
import math, functools
from unittest.mock import patch
import manifold_v2 as v
v._t_crit_alpha=functools.lru_cache(64)(v._t_crit_alpha)
Ledger=v.RiskBudgetLedger
with tempfile.TemporaryDirectory() as td:
    root=Path(td)
    for name in ["manifold_v1","manifold_v2"]:
        (root/(name+".py")).write_bytes(get(name+".py"))
    # Both processes open the same empty path before either can reserve.
    worker="""from manifold_v2 import RiskBudgetLedger
l=RiskBudgetLedger('race.json')
print('ready',flush=True)
print(l.reserve(input()),flush=True)
"""
    procs=[subprocess.Popen([sys.executable,"-B","-c",worker],cwd=td,text=True,
             stdin=subprocess.PIPE,stdout=subprocess.PIPE) for _ in range(2)]
    for proc in procs:
        assert proc.stdout.readline().strip()=="ready"
    for proc,key in zip(procs,["A","B"]):
        print(key,proc.communicate(key+chr(10),timeout=20)[0].strip())
        assert proc.returncode==0
    print("reloaded",Ledger(root/"race.json").reservations)
    p=root/"fail.json"
    l=Ledger(p)
    with patch.object(os,"replace",side_effect=OSError("simulated replace failure")):
        try: l.reserve("C")
        except OSError: print("replace failed")
    print("retry",l.reserve("C"),"on disk",p.exists(),"new process state via reload",Ledger(p).reserve("D"))
    l=Ledger(root/"split.json")
    print("split20",l.reserve("X",20),"spent",l.total_spent,"changed split",l.reserve("X",1))
    print("session on mismatched reopen",Ledger(l.path,session_id="other").session_id)
# Fully covered scalar probe. Shared Gaussian shock within one batch.
rng=np.random.default_rng(109100)
for rho in (0,.25,.5,.9):
    z=rng.normal(size=(20000,8))*math.sqrt(1-rho)+rng.normal(size=(20000,1))*math.sqrt(rho)
    t=z.mean(1)*math.sqrt(8)/z.std(1,ddof=1)
    c=v._t_crit_alpha(7,.05)
    for i in range(100):
        assert v.verify_probe_only(np.ones(1),np.zeros(1),np.array([.3]),np.ones((8,1)),.15+z[i,:,None])[0]==(t[i]>c)
    print("rho, null acceptance raw, known-rho adjusted",rho,(t>c).mean(),(t>c*math.sqrt((1+7*rho)/(1-rho))).mean())
# Directional calibration without repeats and under drift.
print("all singleton ICC",v.estimate_directional_group_corr(np.arange(10.)[:,None],np.arange(10),np.ones(1)))
for train,test in [(.1,.9),(.9,.1),(.5,.5)]:
    estimates=[]
    for i in range(300):
        y=math.sqrt(train)*rng.normal(size=50).repeat(4)+math.sqrt(1-train)*rng.normal(size=200)
        estimates.append(v.estimate_directional_group_corr(y[:,None],np.arange(50).repeat(4),np.ones(1)))
    z=rng.standard_t(15,size=(300,1000))
    hits=z>v._t_crit_95(15)*np.sqrt((1+7*np.array(estimates)[:,None])/(1+7*test))
    print("train rho, test rho, mean ICC, null acceptance",train,test,np.mean(estimates),hits.mean())

# Compare long-lived vs discounted signed bins at identical expert discount.
def phase(seed,first,second):
    g=np.random.default_rng(seed)
    due={}
    last={}
    bins=np.zeros((16,4))
    touched=np.zeros(16)
    a=b=c=0.
    loss=[[],[]]
    disc=math.exp(-1/250)
    for t in range(3000):
        a*=disc
        b*=disc
        c*=disc
        if t in due:
            f,ts,y,old,k,s,u,d=due.pop(t)
            if k>=0:
                agreement=(2*y-1)*(2*old-1)
                bins[k,2:]*=math.exp(-(t-touched[k])/250)
                touched[k]=t
                bins[k]+=[agreement,1,agreement,1]
                a+=(d-y)**2-(s-y)**2
                b+=(d-y)**2-(u-y)**2
                c+=(d-y)**2-.25
            last[f]=(ts,y)
        rare=int(g.random()<.1)
        f=int(g.integers(50))+50*rare
        flip=t//first if t<1500 else (t-1500)//second
        y=int((f%50<25)^bool(flip%2))
        old,k,s,u,d=.5,-1,.5,.5,.5
        if f in last:
            ts,old=last[f]
            age=t-ts
            k=min(15,age//100)
            r,n,h,m=bins[k]
            w=math.exp(-(t-touched[k])/250)
            s+=(old-.5)*r/(8+n)
            u+=(old-.5)*h*w/(8+m*w)
            d+=(old-.5)*math.exp(-age/250)
        if t>=1500:
            def blend(v,score):
                return (v*math.exp(score)+d+.5*math.exp(c))/(1+math.exp(score)+math.exp(c))
            loss[rare].append([(p-y)**2 for p in (d,blend(s,a),blend(u,b),u)])
        if g.random()<.25:
            due[t+100]=(f,t,y,old,k,s,u,d)
    return np.array([np.mean(v,0) for v in loss])
for pair in [(250,100000),(100000,250),(750,250),(250,750)]:
    z=np.array([phase(seed,*pair) for seed in range(109400,109500)])
    print("phase 2 hot/rare, decay, old bins blend, discounted bins blend, discounted signed",pair,z.mean(0).round(5))
    diff=z[:,:,2]-z[:,:,1]
    print("paired delta and 1.96 SE",diff.mean(0),1.96*diff.std(0,ddof=1)/10)
