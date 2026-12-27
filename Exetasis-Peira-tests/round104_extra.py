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

parent="e49bf8daa580133c1c8ee45ed3588de484acb0a9"
rev="0200fa7dae868411464e665bdfe2ddf0137a7cac"
expected="3e0911b66ab9ec4cba953ce60bc198bea4ef07008fda42b81039928427362ffb"
n=104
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

from manifold_v2 import verify_write_with_coverage as gate, _t_crit_95
from manifold_v1 import _norm_rows
# Boundary case y=e1, m=0, delta=2e1, true gain exactly zero.
# Only the first output enters the directional statistic.
g=np.random.default_rng(105120)
x=np.eye(16)[0]
X=_norm_rows(g.normal(size=(20,16)))
err1,err2=g.normal(size=(2,20000,20))
def acceptance(design,noise):
    pinv=np.linalg.pinv(design)
    h=x@pinv
    nu=len(design)-16
    residual=noise-(noise@pinv.T)@design.T
    score=(noise@h)*np.sqrt(nu)/(np.linalg.norm(h)*np.linalg.norm(residual,axis=1))
    accepted=score>_t_crit_95(nu)
    for e,decision in zip(noise[:50],accepted[:50]):
        Y=design.copy()
        Y[:,0]+=e
        assert gate(x,np.zeros(16),2*x,design,Y)[0]==decision
    return float(accepted.mean())
for rho in (0,.25,.5,.9,1.):
    second=rho*err1+np.sqrt(1-rho**2)*err2
    print("rho, 40 raw rows, 20 independent pair means",rho,
          acceptance(np.vstack([X,X]),np.hstack([err1,second])),
          acceptance(X,(err1+second)/2))

# The optional norm bound must describe the true mapping on unseen axes.
I=np.eye(16)
D=I.copy()
D[-1,-1]=2
V=np.tile(I[:-1],(2,1))
eps=.0009
target=np.sqrt(1-eps**2)*I[0]+eps*I[-1]
m=D@target
step=-.3*m[-1]*I[-1]
for bound in (None,1.,2.):
    print("L, decision, actual gain",bound,gate(target,m,step,V,V@D.T,operator_norm_bound=bound),-step@step)

# Replay R104 traffic. Use 0.5 until the first audit arrives. Thereafter
# use the most recent label with exponential decay towards 0.5.
# Neither the time nor the occurrence of a reversal is exposed to the rule.
def stream(seed,period,flips,cap=1.):
    g=np.random.default_rng(seed)
    noise=np.random.default_rng(seed+8000000)
    base=np.arange(100)%50<25
    queue={}
    last={}
    errs=[[],[]]
    for t in range(1500):
        if t in queue:
            f,label,issued=queue.pop(t)
            last[f]=(label,issued)
        rare=g.random()<.1
        f=int(g.integers(50,100)) if rare else int(g.integers(0,50))
        y=float(base[f] ^ bool((t//period)%2))
        w=.5
        if f in last:
            value,issued=last[f]
            w+=(value-.5)*np.exp(-(t-issued)/250)
        errs[int(rare)].append((min(cap,w)-y)**2)
        if g.random()<.25:
            queue[t+100]=(f,1-y if noise.random()<flips else y,t)
    return np.array([np.mean(z) for z in errs])
for start,n,period,flips in [(104400,20,750,0),(105400,200,750,0),(105400,200,750,.1),(105400,200,250,.1),(105400,200,1500,.1)]:
    results=np.array([stream(i,period,flips) for i in range(start,start+n)])
    b=np.random.default_rng(105501).integers(0,n,size=(5000,n))
    print("seed start,n,period,flip,hot rare,95% bootstrap limits",start,n,period,flips,
          results.mean(0).round(5),np.quantile(results[b].mean(1),[.025,.975],axis=0).round(5))

for period in (750,250):
    for cap in (.5,1.):
        a=np.array([stream(i,period,0,cap) for i in range(105400,105600)])
        print("clean labels, period, cap, hot rare",period,cap,a.mean(0).round(5))
