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
    parent="fd3643ad2b1b3e4dd55fa5677df8f624fba7568f"
    rev="10469e49ef91e025da3dfe67cdaa96d4cf0e6fab"
    expected="bf1d3f4d3cdacb6a911e6b1c6e1b776cc2a886cd1c23f24eb355e09829b4b4f0"
    n=114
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
    # Search for multiple minima. Shifting beta translates all margins equally.
    g=np.random.default_rng(115100)
    sizes=np.array([1,2,4,8,32,256,2048])
    ids=np.arange(7).repeat(sizes)
    x=np.array([1.,0.])
    c=v._t_crit_alpha(5,.05)
    for attempt in range(40):
        X=np.linalg.qr(g.normal(size=(7,2)))[0]
        E=.02*g.normal(size=(5000,7))
        def margin(r):
            w=1/np.sqrt(r+(1-r)/sizes)
            A=X*w[:,None]
            B=E*w
            pinv=np.linalg.pinv(A)
            h=x@pinv
            return B@h-c*np.linalg.norm(h)*np.linalg.norm(B-(B@pinv.T)@A.T,axis=1)/np.sqrt(5)
        grid=np.array([margin(r) for r in np.linspace(0,1,101)])
        test=margin(.002)
        diff=grid.min(0)-test
        i=np.argmax(np.where(grid.argmin(0)>2,diff,-np.inf))
        if grid[:,i].argmin()<=2 or diff[i]<.0001: continue
        beta=.15-.5*(test[i]+grid[:,i].min())
        Y=(beta*X[:,0]+E[i])[:,None]
        args=(x,np.zeros(1),np.array([.3]),X[ids],Y[ids],ids)
        out=v.verify_probe_only_minimax_corr(*args)
        check=v.verify_probe_only(*args[:-1],batch_ids=ids,batch_corr=.002)
        if out[0] and not check[0]:
            print("selected stress case attempt, row, beta",attempt,i,beta)
            print("default",out,"at rho=.002",check,"margin",check[2]-c*check[3])
            print("1001-point search",v.verify_probe_only_minimax_corr(*args,grid_n=1001))
            print("X",X.tolist(),"Y",Y.ravel().tolist())
            break
    else: print("no disagreement")

    # Scalar output, x=e1, delta=0.3, m=0. Fixed full-rank design.
    # Return lower bound on predicted value minus 0.15 and Student margin.
    def certify(y,limit=300):
        from functools import lru_cache
        @lru_cache(None)
        def evaluate(r):
            w=1/np.sqrt(r+(1-r)/sizes)
            A=X*w[:,None]
            b=y*w
            pinv=np.linalg.pinv(A)
            theta=pinv@b
            rss=np.sum((b-A@theta)**2)
            return theta[0]-.15,rss,np.linalg.norm(x@pinv)
        pending=[(0.,1.)]
        while pending:
            a,b=pending.pop()
            if evaluate.cache_info().currsize>=limit: return "defer",evaluate.cache_info().currsize
            ta,ra,ha=evaluate(a)
            tb,rb,hb=evaluate(b)
            count=evaluate.cache_info().currsize
            if min(ta-c*ha*np.sqrt(ra/5),tb-c*hb*np.sqrt(rb/5))<=0:
                return "reject",count
            bound=tb-hb*(np.sqrt(max(0.,ra-rb))+c*np.sqrt(ra/5))
            if bound>1e-10: continue
            mid=(a+b)/2
            if mid==a or mid==b: return "defer",count
            pending.extend([(mid,b),(a,mid)])
        return "accept",evaluate.cache_info().currsize
    print("adaptive interval witness",certify(Y.ravel()))
    rng=np.random.default_rng(115101)
    for beta in [.15,.25]:
        samples=beta*X[:,0]+.04*rng.normal(size=(500,7))*np.sqrt(.25+.75/sizes)
        vals=[certify(y) for y in samples]
        counts=[n for outcome,n in vals]
        dense=np.ones(len(samples),dtype=bool)
        for r in np.linspace(0,1,1001):
            w=1/np.sqrt(r+(1-r)/sizes)
            A=X*w[:,None]
            B=samples*w
            pinv=np.linalg.pinv(A)
            theta=B@pinv.T
            dense &= theta[:,0]-.15>c*np.linalg.norm(x@pinv)*np.linalg.norm(B-theta@A.T,axis=1)/np.sqrt(5)
        print("beta, accept/reject/defer, median/p95 evaluations, dense accepts, adaptive accepts denied by grid",
              beta,[sum(a==label for a,n in vals) for label in ("accept","reject","defer")],
              np.percentile(counts,[50,95]),dense.sum(),sum(a=="accept" and not ok for (a,n),ok in zip(vals,dense)))
