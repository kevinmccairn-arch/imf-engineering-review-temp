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

parent="9461ff233fc13e74dab85914a5026fb8d15c2c8e"
rev="39b3dd98dbe52d96b0790db28051e1417b299488"
expected="44cbed8c6dea1b5425cb8e80de76f6f1c59a0eb25c02951ab5cab9cc81bc1397"
n=106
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
from manifold_v2 import verify_write_with_coverage as gate, _t_crit_alpha, _t_crit_95
import math
# Independent angular quadrature, normalized by half interval.
for nu in [16,128,1024,4096,16384]:
    t=_t_crit_alpha(nu,.05)
    def tail(n):
        u,w=np.polynomial.legendre.leggauss(n)
        def area(a):
            h=(np.pi/2-a)/2
            return h*(w@np.cos(a+h*(u+1))**(nu-1))
        return .5*area(np.arctan(t/np.sqrt(nu)))/area(0.)
    p=tail(256)
    assert abs(p-tail(128))<1e-10
    print("nu, cutoff, independent tail, delta",nu,t,p,p-.05)
# Same 30 exact historical rows as Q3. Boundary operator on e16.
I=np.eye(16)
x=I[-1]
g=np.random.default_rng(107300)
for n in (1,2,4,8):
    X=np.vstack([I[:15],I[:15],np.tile(x,(n,1))])
    e=g.normal(size=(20000,n))*.01
    mu=e.mean(1)
    rss=((e-mu[:,None])**2).sum(1)
    pooled=mu>_t_crit_95(14+n)*np.sqrt(rss/(n*(14+n)))
    local=mu>_t_crit_95(n-1)*np.sqrt(rss/(n*(n-1))) if n>1 else np.zeros(len(e),bool)
    for row,ok in zip(e[:200],pooled):
        Y=X.copy()
        Y[-n:,-1]=.15+row
        assert gate(x,0*x,.3*x,X,Y,mode="directional")[0]==ok
    print("null probes, pooled, probe-only (abstain n=1)",n,pooled.mean(),local.mean())
print("two probe exact pooled risk",.5-math.atan(_t_crit_95(16)/4)/math.pi)
# Orthogonal groups. 16th direction has 8 repeats, other directions
# have two singleton groups each. Independent Gaussian groups.
X=np.vstack([I[:15],I[:15],np.tile(x,(8,1))])
ids=np.r_[np.arange(30),np.full(8,30)]
for rho in (0.,.5,1.):
    base=g.normal(size=(20000,30))
    target=g.normal(size=(20000,8))*np.sqrt(1-rho)+g.normal(size=(20000,1))*np.sqrt(rho)
    sigma=np.sqrt(((base[:,:15]-base[:,15:])**2).sum(1)/30)
    for assumed in (0.,.5,1.):
        ok=target.mean(1)>_t_crit_95(15)*sigma*np.sqrt(assumed+(1-assumed)/8)
        for i in range(50):
            Y=X.copy()
            Y[:30,-1]=base[i]
            Y[30:,-1]=.15+target[i]
            assert gate(x,0*x,.3*x,X,Y,mode="directional",group_ids=ids,group_corr=assumed)[0]==ok[i]
        print("true rho, assumed, false acceptance",rho,assumed,ok.mean())

# Fresh delayed-feedback streams. Two experts and an equal-prior
# exponential mixture. Update only from saved predictions at audit arrival.
def pilot(seed,period):
    rng=np.random.default_rng(seed)
    periods=np.full(100,period) if period else np.tile([250,750,10000,250,750],20)
    due={}
    last={}
    sums=np.zeros(16)
    counts=np.full(16,8.)
    advantage=0.
    losses=[[],[]]
    for t in range(1500):
        if t in due:
            f,ts,y,old,b,s,d=due.pop(t)
            if b>=0:
                sums[b]+=(2*y-1)*(2*old-1)
                counts[b]+=1
                advantage+=(d-y)**2-(s-y)**2
            last[f]=(ts,y)
        rare=int(rng.random()<.1)
        f=int(rng.integers(50))+50*rare
        y=int((f%50<25)^bool((t//periods[f])%2))
        old,b,s,d=.5,-1,.5,.5
        if f in last:
            ts,old=last[f]
            age=t-ts
            b=min(15,age//100)
            s+=(old-.5)*sums[b]/counts[b]
            d+=(old-.5)*math.exp(-age/250)
        mix=d+(s-d)/(1+math.exp(-advantage))
        losses[rare].append(((s-y)**2,(d-y)**2,(mix-y)**2))
        if rng.random()<.25:
            due[t+100]=(f,t,y,old,b,s,d)
    return np.array([np.mean(a,axis=0) for a in losses])
for period in (10000,750,250,0):
    results=np.array([pilot(seed,period) for seed in range(107400,107600)])
    print("period (0=mixed), hot/rare, signed decay mixture",period,results.mean(0).round(5))
