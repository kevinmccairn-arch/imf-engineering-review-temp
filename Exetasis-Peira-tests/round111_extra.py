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

if __name__ == "__main__":
    parent="1be0c70ccfc7cca045fde77dd847188921d4b8ed"
    rev="61e9ba7861108f538177e88cb60ede904c9d5d58"
    expected="9261256e7454fe3f38051b5f3e0b306b1f8102d8d0b333ab956d5e46b001fed2"
    n=111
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
    import manifold_v2 as v
    from manifold_v1 import _norm_rows
    import math
    # R111 Q1 fallback data and proposed step. Compare shrinkage on identical targets.
    g=np.random.default_rng(111100)
    full=_norm_rows(g.normal(size=(512,384)))
    noisy=_norm_rows(.8*full+.6*g.normal(size=full.shape))
    print("fallback mean paired cosine",np.mean((noisy*full).sum(1)))
    for count in [512,128]:
        train=full[:count]
        P=np.linalg.svd(train-train.mean(0),full_matrices=False)[2][:32].T
        X,Y=_norm_rows(noisy@P),_norm_rows(full@P)
        D=np.linalg.lstsq(X[:128],Y[:128],rcond=None)[0]
        x,y=X[256:320],Y[256:320]
        for label,pred in [("identity",x),("adapter",.7*x+.3*x@D),("shrink",.7*x),("zero",0*x)]:
            err=np.linalg.norm(pred-y,axis=1)**2
            cos=(_norm_rows(pred)*y).sum(1) if label!="zero" else None
            print("PCA rows",count,label,"mean squared L2, improved count, mean cosine",err.mean(),(err<np.linalg.norm(x-y,axis=1)**2-1e-12).sum(),None if cos is None else cos.mean())
    # R111 Q4 default margin vs ledger-adjusted margin for fixed independent nulls.
    with tempfile.TemporaryDirectory() as td:
        ledger=v.RiskBudgetLedger(Path(td)/"risk.db")
        alphas=[ledger.reserve(str(k),payload_hash=str(k))[1] for k in range(60)]
        print("sum and independent any false accept default / ledger",sum(alphas),1-.95**60,1-np.prod(1-np.array(alphas)))
        # Construct a df16 t statistic of 2 with 17 observations.
        X=np.ones((17,1))
        y=np.arange(-8.,9.)
        y=.15+y+2*y.std(ddof=1)/math.sqrt(17)
        args=(np.ones(1),np.zeros(1),np.array([.3]),X,y[:,None])
        print("default gate",v.verify_write_with_coverage(*args))
        for k in [0,59]:
            c=v._t_crit_alpha(16,alphas[k])
            print(k+1,"cutoff and gate",c,v.verify_write_with_coverage(*args,t_margin=c))
    # rho=1 as conservative? Model each of two possible leverage layouts.
    g=np.random.default_rng(112300)
    for rho in [0,.25,.5,.9]:
        z=g.standard_t(5,20000)
        sd=math.sqrt(rho+(1-rho)/8)
        c=v._t_crit_alpha(5,.05)
        print("rho, assumed 1 null rates singleton vs repeated target",rho,(z>c*sd).mean(),(z>c/sd).mean())

"""Independent Round 110 phase pilot. Run with NumPy."""
import math
import numpy as np
def phase(seed,first,second,tau):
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
                bins[k,2:]*=math.exp(-(t-touched[k])/tau)
                touched[k]=t
                bins[k]+=[agreement,1,agreement,1]
                a+=(d-y)**2-(s-y)**2
                b+=(d-y)**2-(u-y)**2
                c+=(d-y)**2-.25
            last[f]=(ts,y)
        rare=int(g.random()<.1)
        f=int(g.integers(50))+50*rare
        flip=t//first if t<1500 else (1499//first)+(t-1500)//second
        y=int((f%50<25)^bool(flip%2))
        old,k,s,u,d=.5,-1,.5,.5,.5
        if f in last:
            ts,old=last[f]
            age=t-ts
            k=min(15,age//100)
            r,n,h,m=bins[k]
            w=math.exp(-(t-touched[k])/tau)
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

if __name__=="__main__":
    for pair in [(250,100000),(100000,250),(750,250),(250,750)]:
        z=np.array([phase(seed,*pair,250) for seed in range(110400,110460)])
        diff=z[:,:,2]-z[:,:,0]
        print(pair,"continuous hot/rare decay, orig, disc blend, signed",z.mean(0).round(6))
        print("blend minus decay, 1.96 SE",diff.mean(0),1.96*diff.std(0,ddof=1)/math.sqrt(len(z)))
