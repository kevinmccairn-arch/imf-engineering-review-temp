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

parent="6a2a219d88b30aac19fdfa3bb3554c345657949a"
rev="98a2ddbde32c6cf86e3bf7c3605df684d9993928"
expected="febe387ad21c0e7f1a9f8f4b65fb51134dca44cfb3ad372c60c71dcb36f92fb5"
n=109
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
import math
import manifold_v2 as v
Ledger=v.RiskBudgetLedger
with tempfile.TemporaryDirectory() as td:
    root=Path(td)
    for name in ["manifold_v1","manifold_v2"]:
        (root/(name+".py")).write_bytes(get(name+".py"))
    worker="""import os,sys
from manifold_v2 import RiskBudgetLedger
l=RiskBudgetLedger("ledger.db")
key=sys.argv[1]
if key in ["before","after"]:
    def stop(conn):
        if key=="after": conn.execute("COMMIT")
        os._exit(73)
    l._commit_tx=stop
    l.reserve(key)
else:
    for i in range(125):
        l.reserve(key+"-"+str(i))
    l.reserve("shared")
"""
    def start(key):
        return subprocess.Popen([sys.executable,"-B","-c",worker,key],cwd=td)
    p=root/"ledger.db"
    for key in ["before","after"]:
        assert start(key).wait(timeout=30)==73
        l=Ledger(p)
        print(key,"persisted",key in l.reservations,"retry",l.reserve(key))
    workers=[start(str(i)) for i in range(8)]
    assert all(w.wait(timeout=120)==0 for w in workers)
    l=Ledger(p)
    rows=l.reservations
    assert len(rows)==1003 and {j for j,a in rows.values()}==set(range(1,1004))
    print("8 workers plus crash tests",len(rows),"distinct IDs, spent",l.total_spent)
    a,b=Ledger(p),Ledger(p)
    print("two open handles",a.reserve("A"),b.reserve("B"))
    try:
        a.reserve("fraction",1.5)
    except ValueError:
        print("fractional split rejected")
    else:
        print("fractional split accepted",a.reservations["fraction"])
# One independent batch spans first coordinate. Six other batches
# of eight repeats estimate the residual variance on second coordinate.
g=np.random.default_rng(110200)
X=np.eye(2)[[0]+[1]*48]
ids=np.repeat(np.arange(7),[1]+[8]*6)
for rho in (0,.25,.5,.9):
    errors=g.normal(size=(20000,7))[:,ids]*math.sqrt(rho)+g.normal(size=(20000,49))*math.sqrt(1-rho)
    t=errors[:,0]/errors[:,1:].reshape(-1,6,8).mean(2).std(1,ddof=1)
    c=v._t_crit_alpha(5,.05)
    for row,ok in zip(errors[:100],t[:100]>c):
        Y=(.15*X[:,0]+row)[:,None]
        assert v.verify_probe_only(X[0],np.zeros(1),np.array([.3]),X,Y,batch_ids=ids)[0]==ok
    print("rho, unweighted, known variance",rho,(t>c).mean(),(t*math.sqrt(rho+(1-rho)/8)>c).mean())
# Causal rolling calibration. Each decision precedes one new calibration group.
G=5000
r=np.r_[np.full(50,.1),np.full(100,.9)]
hist=np.sqrt(r)[None,:,None]*g.normal(size=(G,150,1))+np.sqrt(1-r)[None,:,None]*g.normal(size=(G,150,4))
def rolling(a):
    cs=np.cumsum(np.column_stack((np.zeros(G),a)),axis=1)
    return cs[:,50:-1]-cs[:,:-51]
means=hist.mean(2)
between=4*(rolling(means**2)-rolling(means)**2/50)/49
within=rolling(hist.var(2,ddof=1))/50
icc=np.clip((between-within)/(between+3*within),0,1)
for i in range(10):
    for t in [0,25,50]:
        assert np.isclose(icc[i,t],v.estimate_directional_group_corr(hist[i,t:t+50].reshape(-1,1),np.arange(50).repeat(4),np.ones(1)))
hit=g.standard_t(15,size=icc.shape)>v._t_crit_95(15)*np.sqrt((1+7*icc)/7.3)
for start,end in [(0,10),(10,25),(25,50),(50,100)]:
    print("post shift [start,end), mean ICC, null rate",start,end,icc[:,start:end].mean(),hit[:,start:end].mean())
