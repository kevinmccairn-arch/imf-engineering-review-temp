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
    parent="ced11a0a21fb65571ea9929a4f96c2c40f8653de"
    rev="fd3643ad2b1b3e4dd55fa5677df8f624fba7568f"
    expected="ff5d4b9b32227a8ba497ba8223f79b9216fdcd20163d2971f73241caaf94094c"
    n=113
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
    import math
    # Original design and noiseless projected response.
    Q=np.linalg.qr(np.random.default_rng(113300).normal(size=(7,2)))[0]
    x=Q[0]
    sizes=np.array([1,2,3,4,8,16,32])
    ids=np.arange(7).repeat(sizes)
    target=np.zeros((7,2))
    target[0]=.15*x
    print("leverage",x@x,"relative fit residual",np.linalg.norm(target-Q@(Q.T@target))/np.linalg.norm(target))
    print("noiseless published design",v.verify_probe_only(x,0*x,.3*x,Q[ids],target[ids],batch_ids=ids,batch_corr=1.))
    # Use independent Gaussian batch means with known common correlation.
    # For y_i = beta * Q_i the gain at x is .6*(beta-.15)*||x||^2.
    rng=np.random.default_rng(114100)
    n=20000
    E=.04*rng.normal(size=(n,7))*np.sqrt(.25+.75/sizes)
    c=v._t_crit_alpha(5,.05)
    margin=[]
    for rho in np.linspace(0,1,101):
        w=1/np.sqrt(rho+(1-rho)/sizes)
        A=Q*w[:,None]
        B=E*w
        pinv=np.linalg.pinv(A)
        h=x@pinv
        margin.append(B@h-c*np.linalg.norm(h)*np.linalg.norm(B-B@pinv.T@A.T,axis=1)/math.sqrt(5))
    margin=np.array(margin)
    for beta in (.13,.15,.19,.25):
        M=margin+(beta-.15)*np.linalg.norm(x)
        ep=(M[0]>0)&(M[-1]>0)
        grid=M.min(0)>0
        print("beta, endpoints, grid, known rho, missed interior",beta,ep.mean(),grid.mean(),(M[25]>0).mean(),sum(ep&~grid))
        for i in np.r_[0:12,np.flatnonzero(ep&~grid)[:4]]:
            Y=beta*Q+np.outer(E[i],x/np.linalg.norm(x))
            ok,r,m=v.verify_probe_only_minimax_corr(x,0*x,.3*x,Q[ids],Y[ids],ids)
            assert ok==grid[i]
    # Same one-dimensional problem in two ambient representations.
    # 7 unique rows, rank 1, 6 residual DOF. t statistic fixed at 2.5.
    v0=np.arange(-3.,4.)
    Y=(.15+v0+2.5*v0.std(ddof=1)/math.sqrt(7))[:,None]
    for dim in [1,6]:
        q=np.eye(dim)[0]
        X=np.tile(q,(7,1))
        args=(q,np.zeros(1),np.array([.3]),X,Y)
        print("width, probe, minimax",dim,v.verify_probe_only(*args,batch_ids=np.arange(7)),v.verify_probe_only_minimax_corr(*args,np.arange(7)))
    # Capture per-stream losses without changing predictions.
    ns={"__file__":__file__,"pairs":[]}
    src=script.decode().split("def run_q5")[0]
    exec(src.replace("        out[mode] =", "        pairs.append(np.array([eh,er]))\n        out[mode] ="),ns)
    ns["run_q4_watermarked_temporal"]()
    d=ns["pairs"][1]-ns["pairs"][0]
    b=np.random.default_rng(114400).integers(0,40,(10000,40))
    print("blend minus decay, hot/rare",d.mean(1),"paired bootstrap 95 pct",np.quantile(d[:,b].mean(2),[.025,.975],axis=1))
