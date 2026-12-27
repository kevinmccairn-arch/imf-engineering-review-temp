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

parent="39b3dd98dbe52d96b0790db28051e1417b299488"
rev="703759e1a3d1005a126c8a135f2573f15365e5a3"
expected="a06bfaa42110287a590ff9af3b2a2a3adad751aa4c355b0e66ce1c5f4e68c94c"
n=107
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
from manifold_v2 import verify_probe_only, estimate_group_corr, verify_write_with_coverage, _t_crit_alpha
import math
# Two operators differing only in a missing coordinate.
X=np.tile([1.,0.],(4,1))
x=np.array([1.,.0009])
m=np.zeros(2)
delta=np.array([.3,0.])
for coeff in [-1.,1.]:
    D=np.array([[.1504,coeff],[0.,0.]])
    def probe(A):
        return verify_probe_only(x,m,delta,A,A@D.T)
    print("unobserved coefficient, true gain, repeated e1, plus e2",coeff,
          2*delta@(D@x)-delta@delta,probe(X),probe(np.vstack([X,[0.,1.]])))
# Independent angular quadrature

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

# Estimate correlation on fresh historical residuals. One coordinate
# has correlated noise and the other 15 are independent.
rng=np.random.default_rng(108200)
ids=np.repeat(np.arange(50),4)
I=np.eye(16)
X=np.vstack([np.tile(I[0],(8,1)),I[1:],I[1:]])
gids=np.r_[np.zeros(8,int),np.arange(1,31)]
for rho in [.5,.9]:
    rates=[]
    for history in range(200):
        H=rng.normal(size=(200,16))
        H[:,0]=np.sqrt(rho)*rng.normal(size=50).repeat(4)+np.sqrt(1-rho)*H[:,0]
        pooled=estimate_group_corr(H,ids)
        proj=estimate_group_corr(H[:,:1],ids)
        y=np.sqrt(rho)*rng.normal(size=(1000,1))+np.sqrt(1-rho)*rng.normal(size=(1000,8))
        other=rng.normal(size=(1000,30))
        s=np.sqrt(((other[:,:15]-other[:,15:])**2).sum(1)/30)
        def accept(r):
            return y.mean(1)>_t_crit_alpha_cached*s*np.sqrt(r+(1-r)/8)
        if history==0:
            from manifold_v2 import _t_crit_95
            _t_crit_alpha_cached=_t_crit_95(15)
            for r in [pooled,proj,rho]:
                for i,ok in enumerate(accept(r)[:100]):
                    Y=np.zeros_like(X)
                    Y[:,0]=np.r_[.15+y[i],other[i]]
                    assert verify_write_with_coverage(I[0],0*I[0],.3*I[0],X,Y,mode="directional",group_ids=gids,group_corr=r)[0]==ok
        rates.append([pooled,proj,*[accept(r).mean() for r in [pooled,proj,rho]]])
    print("rho, mean estimates pooled/projected, null rates pooled/projected/oracle",rho,np.mean(rates,0))
    print("projected per-history empirical rate p10/50/90",np.quantile(np.array(rates)[:,3],[.1,.5,.9]))
# Independent uniform null p-values, 100 trials with 20 proposals each.
a=.05/(np.arange(1.,101)*np.arange(2.,102))
for name,b,mult in [("fresh confirmation",a,1),("unpaid best of 20",a,20),("paid best of 20",a/20,20),("reset after 50",np.tile(a[:50],2),1)]:
    print(name,"exact any false accept", -math.expm1(mult*np.log1p(-b).sum()))

# Fresh delayed-feedback streams. Two experts and an equal-prior
# exponential mixture. Update only from saved predictions at audit arrival.
def pilot(seed,period):
    rng=np.random.default_rng(seed)
    first,second=period
    due={}
    last={}
    sums=np.zeros(16)
    counts=np.full(16,8.)
    advantage=discounted=0.
    neutral_adv=0.
    losses=[[],[]]
    for t in range(3000):
        neutral_adv*=math.exp(-1/250)
        discounted*=math.exp(-1/250)
        if t in due:
            f,ts,y,old,b,s,d=due.pop(t)
            if b>=0:
                sums[b]+=(2*y-1)*(2*old-1)
                counts[b]+=1
                neutral_adv+=(d-y)**2-.25
                discounted+=(d-y)**2-(s-y)**2
                advantage+=(d-y)**2-(s-y)**2
            last[f]=(ts,y)
        rare=int(rng.random()<.1)
        f=int(rng.integers(50))+50*rare
        flips=t//first if t<1500 else 1499//first+(t-1500)//second
        y=int((f%50<25)^bool(flips%2))
        old,b,s,d=.5,-1,.5,.5
        if f in last:
            ts,old=last[f]
            age=t-ts
            b=min(15,age//100)
            s+=(old-.5)*sums[b]/counts[b]
            d+=(old-.5)*math.exp(-age/250)
        mix=d+(s-d)/(1+math.exp(-advantage))
        alt=d+(s-d)/(1+math.exp(-discounted))
        three=(s*math.exp(discounted)+d+.5*math.exp(neutral_adv))/(1+math.exp(discounted)+math.exp(neutral_adv))
        if t>=1500:
            losses[rare].append(((s-y)**2,(d-y)**2,(mix-y)**2,(alt-y)**2,(three-y)**2))
        if rng.random()<.25:
            due[t+100]=(f,t,y,old,b,s,d)
    return np.array([np.mean(a,axis=0) for a in losses])

for pair in [(250,10000),(10000,250),(750,250),(250,750)]:
    z=np.array([pilot(seed,pair) for seed in range(108400,108500)])
    diff=z[:,:,3]-z[:,:,2]
    print("periods, phase two hot/rare, signed decay cumulative discounted three",pair,z.mean(0).round(5))
    print("paired discounted-cumulative mean and 1.96 SE",diff.mean(0),1.96*diff.std(0,ddof=1)/10)
