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
    parent="61e9ba7861108f538177e88cb60ede904c9d5d58"
    rev="ced11a0a21fb65571ea9929a4f96c2c40f8653de"
    expected="6826f063ad878ab54ca51b38462d64a2b98b78c7ac7521aa677cff5809feb35c"
    n=112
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
    # A t statistic of 2 on 16 residual degrees of freedom.
    y=np.arange(-8.,9.)
    y=.15+y+2*y.std(ddof=1)/math.sqrt(17)
    args=(np.ones(1),np.zeros(1),np.array([.3]),np.ones((17,1)),y[:,None])
    a=.05/(24*25)
    for margin in (None,1.746):
        print("alpha, margin, decision",a,margin,v.verify_write_with_coverage(*args,alpha=a,t_margin=margin))
    # Look for a fixed observed sample where endpoint and interior decisions disagree.
    g=np.random.default_rng(113300)
    sizes=np.array([1,2,3,4,8,16,32])
    ids=np.arange(7).repeat(sizes)
    c=v._t_crit_alpha(5,.05)
    for attempt in range(100):
        X=g.normal(size=(7,2))
        X/=np.linalg.norm(X,axis=1,keepdims=True)
        x=np.array([1.,0.])
        E=g.normal(size=(20000,7))*np.sqrt(.5+.5/sizes)
        def statistic(rho):
            w=1/np.sqrt(rho+(1-rho)/sizes)
            A=X*w[:,None]
            B=E*w
            pinv=np.linalg.pinv(A)
            h=x@pinv
            return (B@h)*math.sqrt(5)/(np.linalg.norm(h)*np.linalg.norm(B-(B@pinv.T)@A.T,axis=1))
        low,mid,high=map(statistic,[0.,.25,1.])
        idx=np.flatnonzero((low>c+.05)&(high>c+.05)&(mid<c-.05))
        if len(idx):
            i=idx[0]
            print("search attempt, sample, cutoff",attempt,i,c)
            Y=(.15*X[:,0]+E[i])[:,None]
            for r in [0.,.25,1.]:
                ok,reason,gain,se=v.verify_probe_only(x,np.zeros(1),np.array([.3]),X[ids],Y[ids],batch_ids=ids,batch_corr=r)
                print("assumed rho, statistic, accept",r,gain/se,ok)
            break
    else: raise AssertionError("No witness found")
    # Threshold replay using the published twin. Capture inputs and rerun
    # the same gate at fixed 5 percent to test if the allowance changes any decisions.
    with tempfile.TemporaryDirectory() as td:
        (Path(td)/"research_round112.py").write_bytes(script)
        sys.path.insert(0,td)
        import research_round112 as r
        differences=[]
        def compare_thresholds(*args,**kwargs):
            out=v.verify_write_with_coverage(*args,**kwargs)
            kwargs["alpha"]=.05
            differences.append(out[0]!=v.verify_write_with_coverage(*args,**kwargs)[0])
            return out
        r.verify_write_with_coverage=compare_thresholds
        result=r._run_e2e_twin(False,td)
        print("decisions changed by allowance",sum(differences),"of",len(differences))
    # Instrument the exact paired watermark streams with a decay-only baseline.
    source=script.decode().split("def run_q4_monotonic_watermark_temporal")[1].split("def run_q5")[0]
    source="def run_q4_monotonic_watermark_temporal"+source
    ns=vars(r).copy()
    ns['Tuple']=tuple
    for label,expr in [("blend","float(np.dot(pw, ex))"),("decay","wd")]:
        ns["pairs"]=[]
        instrumented=source.replace("w = float(np.dot(pw, ex))","w = "+expr).replace('        key = "monotonic_wm"', '        pairs.append(np.array([eh,er]))\\n        key = "monotonic_wm"'.replace("\\n",chr(10)))
        exec(instrumented,ns)
        ns["run_q4_monotonic_watermark_temporal"]()
        diff=ns["pairs"][1]-ns["pairs"][0]
        print(label,"watermark minus arrival hot/rare, mean and 1.96 SE",diff.mean(1),1.96*diff.std(1,ddof=1)/np.sqrt(diff.shape[1]))
