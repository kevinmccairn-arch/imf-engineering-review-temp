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
    parent="10469e49ef91e025da3dfe67cdaa96d4cf0e6fab"
    rev="3fafac470ef4d8c52843f60fc0a08b27195482ef"
    expected="c8c9f3d142d89965ff84076c4bfbc8adddf0122b0b0c5f9d3cc422c5d3731647"
    n=115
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
    from manifold_v1 import RollingIndexMigrator
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        for f in ("manifold_v1.py","manifold_v2.py","research_round115.py"):
            (root/f).write_bytes(get(f))
        mig=RollingIndexMigrator()
        mig.mu_nat,mig.sd_nat,mig.mu_mig,mig.sd_mig=0.,1.,0.,1.
        z=np.zeros((8,4),np.float32)
        v.ImmutableIndexStoreV2(mig,z,z.copy(),np.zeros(8,bool)).save_checkpoint(root/"idx.npz")
        worker="""import research_round115 as r,os,sys
if sys.argv[1]=="gap":
    save=r.ImmutableIndexStoreV2.save_checkpoint
    def crash(self,*args):
        save(self,*args)
        os._exit(73)
    r.ImmutableIndexStoreV2.save_checkpoint=crash
r._worker_step("led.db","idx.npz","mem.json","pub.jsonl","test","doc",0,1,"same",[1.,0.,0.,0.],True,"none")
"""
        for mode in ["gap","retry","retry"]:
            rc=subprocess.run([sys.executable,"-B","-c",worker,mode],cwd=td).returncode
            assert rc==(73 if mode=="gap" else 0)
            store=v.ImmutableIndexStoreV2.load_checkpoint(root/"idx.npz")
            mem=v.VersionedProvisionalMemoryV2.load_state(json.loads((root/"mem.json").read_text()))
            path=root/"pub.jsonl"
            print(mode,"version, log records, reservations, memory[0,0], index[0,0]",store._version,len(path.read_text().splitlines()) if path.exists() else 0,len(v.RiskBudgetLedger(root/"led.db",session_id="test").reservations),mem.mem[0,0],store._Y[0,0])
    # Compare the two mathematical bounds using the same solver and work limit.
    import math, functools
    X=np.linalg.qr(np.random.default_rng(115100).normal(size=(7,2)))[0]
    sizes=np.array([1,2,4,8,32,256,2048])
    c=v._t_crit_alpha(5,.05)
    @functools.lru_cache(None)
    def design(r):
        w=1/np.sqrt(r+(1-r)/sizes)
        A=X*w[:,None]
        pinv=np.linalg.pinv(A)
        return w,A,pinv,np.linalg.norm(pinv[0])
    def decide(y,tight):
        cache={}
        def evaluate(r):
            if r not in cache:
                w,A,p,h=design(r)
                theta=p@(w*y)
                e=y-X@theta
                rss=np.sum((w*e)**2)
                cache[r]=(theta[0]-.15,rss,h,e,w)
            return cache[r]
        work=[(0.,1.)]
        while work:
            a,b=work.pop()
            for r in [a,b]:
                if r not in cache and len(cache)>=300: return "defer",len(cache)
                t,R,h,e,w=evaluate(r)
                if t<=c*h*np.sqrt(R/5): return "reject",len(cache)
            _,Ra,_,_,wa=evaluate(a)
            drift=np.sqrt(max(0.,Ra-R))
            if tight:
                drift=min(drift,np.linalg.norm((wa**2-w**2)*e/wa))
            if t-h*(drift+c*np.sqrt(Ra/5))>1e-10: continue
            mid=(a+b)/2
            if mid in [a,b]: return "defer",len(cache)
            work.extend([(mid,b),(a,mid)])
        return "accept",len(cache)
    g=np.random.default_rng(115101)
    for beta in (.15,.19,.25):
        ys=beta*X[:,0]+.04*g.normal(size=(500,7))*np.sqrt(.25+.75/sizes)
        dense=np.ones(500,bool)
        for r in np.linspace(0,1,2001):
            w,A,p,h=design(r)
            T=(ys*w)@p.T
            dense &= T[:,0]-.15>c*h*np.linalg.norm(ys*w-T@A.T,axis=1)/np.sqrt(5)
        for tight in (False,True):
            results=[decide(y,tight) for y in ys]
            print("beta, tightened, accept/reject/defer, eval median/p95, accepts denied by grid",beta,tight,[sum(a==label for a,n in results) for label in ["accept","reject","defer"]],np.percentile([n for a,n in results],[50,95]),sum(a=="accept" and not ok for (a,n),ok in zip(results,dense)))
    # Same temporal streams. Reintroduce the earlier last-label decay to neutral.
    source=script.decode().split("def _simulate_temporal")[1].split("def run_q5")[0]
    source="def _simulate_temporal"+source
    source=source.replace("        wm = np.full","        last=np.full(n_facts,.5)\n        wm = np.full").replace("                    wm[f] = iss_t","                    wm[f] = iss_t\n                    last[f]=ty")
    source=source.replace("            if t >= 100:", """            if t >= 100:
                pl=.5+(last[f]-.5)*math.exp(-(t-wm[f])/250)
                losses[f].append([(q-y_clean)**2 for q in (pd,ps,px,pl,.5)])""")
    from typing import Dict,Any,List,Tuple
    losses=[[] for _ in range(6)]
    exec(source)
    _simulate_temporal(115599,40,.030)
    for group in [[0,1],[2,3,4,5]]:
        print("facts, reported decay, signed, selective, last-label decay, neutral",group,np.mean(np.vstack([losses[i] for i in group]),0))
