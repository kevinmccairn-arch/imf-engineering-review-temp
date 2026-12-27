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

parent="0200fa7dae868411464e665bdfe2ddf0137a7cac"
rev="9461ff233fc13e74dab85914a5026fb8d15c2c8e"
expected="dec4633d99dc8ea1a5fadff888374686345ffa5c1af397882ae3823018c1db1c"
n=105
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

from manifold_v2 import verify_write_with_coverage as gate,_t_crit_95
from manifold_v1 import _norm_rows
import math
# Student(16) upper tail via t=4*tan(theta), integral cos(theta)^15.
def tail(t):
    a=math.atan(t/4)
    value=1-math.sin(a)
    for k in range(3,16,2):
        value=((k-1)*value-math.sin(a)*math.cos(a)**(k-1))/k
    return value*math.gamma(8.5)/(math.sqrt(math.pi)*math.gamma(8))
for key,row in j["Q3_stream_risk"].items():
    k=int(key[2:])
    p=tail(row["t_bonf"])
    lo,hi=0.,12.
    for _ in range(60):
        mid=(lo+hi)/2
        if tail(mid)>.05/k: lo=mid
        else: hi=mid
    print(key,"published t, implied alpha, independent episode risk, corrected t, corrected risk",
          row["t_bonf"],round(p,9),round(1-(1-p)**k,7),round(hi,8),round(1-(1-.05/k)**k,7))

# 20 distinct unit input rows. First is the only one spanning e1.
# Zero gain m=0, delta=2e1, y=e1. Residual coordinates other than
# the first are immaterial for this directional test.
g=np.random.default_rng(106111)
X=np.eye(20,16)
X[16:,1:]=_norm_rows(g.normal(size=(4,15)))
x=X[0]
sizes=np.array([1]+[2]*18+[3])
ids=np.repeat(np.arange(20),sizes)
def decisions(A,E):
    P=np.linalg.pinv(A)
    h=x@P
    rem=E-(E@P.T)@A.T
    return E@h>_t_crit_95(4)*np.linalg.norm(h)*np.linalg.norm(rem,axis=1)/2
for rho in (0,.25,.5,1):
    raw=np.sqrt(rho)*g.normal(size=(20000,20))[:,ids]+np.sqrt(1-rho)*g.normal(size=(20000,40))
    means=np.add.reduceat(raw,np.cumsum(sizes)-sizes,axis=1)/sizes
    factors=1/np.sqrt(rho+(1-rho)/sizes)
    unweighted=decisions(X,means)
    weighted=decisions(X*factors[:,None],means*factors)
    for e,ok in zip(raw[:50],unweighted):
        Y=X[ids].copy()
        Y[:,0]+=e
        assert gate(x,np.zeros(16),2*x,X[ids],Y,group_ids=ids)[0]==ok
    print("singleton target rho, unweighted, known-variance weighted",rho,unweighted.mean(),weighted.mean())

# Delayed predictions. Learn signed agreement by age at issue, pooling
# across facts. Prior is 8 neutral observations per bin. No regime labels.
def stream(seed,period,flip,stagger):
    g=np.random.default_rng(seed)
    phase=np.random.default_rng(seed+700000).integers(period,size=100) if stagger else np.zeros(100,int)
    last={}
    due={}
    sums=np.zeros(16)
    count=np.full(16,8.)
    losses=[[],[]]
    for t in range(1500):
        if t in due:
            f,issued,label,old,slot=due.pop(t)
            if slot>=0:
                sums[slot]+=(2*label-1)*(2*old-1)
                count[slot]+=1
            last[f]=(issued,label)
        rare=int(g.random()<.1)
        f=int(g.integers(50,100) if rare else g.integers(50))
        y=int((f%50<25)^bool(((t+phase[f])//period)%2))
        old,slot=.5,-1
        pred=decay=.5
        if f in last:
            issued,old=last[f]
            age=t-issued
            slot=min(15,age//100)
            pred+= (old-.5)*sums[slot]/count[slot]
            decay+=(old-.5)*math.exp(-age/250)
        losses[rare].append(((pred-y)**2,(decay-y)**2))
        if g.random()<.25:
            due[t+100]=(f,t,int(1-y if g.random()<flip else y),old,slot)
    return np.array([np.mean(a,axis=0) for a in losses])
for period,flip,stagger in [(750,0,False),(750,.1,False),(250,0,False),(750,.1,True),(250,.1,True),(1500,0,False)]:
    z=np.array([stream(seed,period,flip,stagger) for seed in range(106400,106600)])
    b=np.random.default_rng(106900).integers(0,200,size=(5000,200))
    print("period flip stagger",period,flip,stagger,"hot/rare by learned, decay",z.mean(0).round(5),
          "learned bootstrap 95% limits",np.quantile(z[b,: ,0].mean(1),[.025,.975],axis=0).round(5))
