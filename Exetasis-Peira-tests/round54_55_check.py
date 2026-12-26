"""Run with NumPy and the source repository as argv[1]."""
import contextlib, hashlib, io, json, math, subprocess, sys, time
from typing import Any, Dict, List
import numpy as np

def run(code, name):
    env = dict(globals())
    exec(code, env)
    with contextlib.redirect_stdout(io.StringIO()):
        return env[name]()
def check(a,b):
    if isinstance(b, dict):
        assert a.keys()==b.keys()
        for k in b:
            if k!="elapsed_s":
                check(a[k],b[k])
    elif isinstance(b,list):
        assert len(a)==len(b)
        for x,y in zip(a,b):
            check(x,y)
    elif isinstance(b,float):
        np.testing.assert_allclose(a,b,atol=1e-8,rtol=1e-6)
    else:
        assert a==b

parent="feee14c99d0a17b5271051e18d4dcfb43ab51910"
sources={}
for n,rev,sha,artifact,start,fns in [
    (54,"14b76e199cfb9219cdc9d64abbb937f0d244a63a","54a2cfdf656b74aca50f9f6beb479e37b4ce9fcc7700fdb54a0f5d58244d4c45","59fba5265f2335d3751f9170b1da1bc2ea215e5255fd00b23e0bf7641b2170bf","run_r13_dynamic_expansion",["run_r13_dynamic_expansion","run_r17_self_correcting","run_r19_attractors","run_r11_branching"]),
    (55,"7adb19ac3ebf70d280ace6e178117d80acc4fff4","7b6c4440ccd3079ce1db76fedd305c59c59a92861a13fcf4859d63bc665e7a99","087607056a285cdee2b35a391d4458c7d6630287f63c6e1661c31aafdd32bbcb","_path_disagreement",["run_q1_path_consistency_repair","run_q2_correlated_evidence","run_q3_auto_write_policy","run_q4_capacity_driven_expansion"])]:
    def git(*args):
        return subprocess.check_output(["git","-C",sys.argv[1],*args])
    def get(path):
        return git("show",rev+":"+path)
    base=f"runs_v3/research_round{n}/"
    raw=get(base+"results.json")
    j=json.loads(raw)
    assert git("rev-parse",rev+"^").decode().strip()==j["commit"]==parent
    assert hashlib.sha256(raw).hexdigest()==get(base+"MANIFEST.sha256").decode().split()[0]==artifact
    script=get(f"research_round{n}.py")
    if hashlib.sha256(script).hexdigest()!=sha or j["script_sha256"]!=sha:
        raise ValueError("Script hash mismatch")
    print(n,"verified parent, script, manifest and artifact",artifact)
    s=script.decode()
    sources[n]=s[s.index("def "+start):s.index("def main(")]
    for fn in fns:
        key,=[k for k in j if k.lower().startswith(fn.split("_")[1]+"_")]
        check(run(sources[n],fn),j[key])
        print(key,"matched")
    parent=rev

# Direct retrieval before any attractor iterations.
s=sources[54].replace("for it in range(1, 31):","for it in range(0):").replace("if float(sims[best]) < 0.95:", "if False:")
print("direct top-1", [r["recovery_acc"] for r in run(s,"run_r19_attractors")["rows"]])
for fn,n,seed in [("run_r13_dynamic_expansion",54,54013),("run_q4_capacity_driven_expansion",55,55004)]:
    ranks=[run(sources[n].replace(str(seed),str(i)),fn).get("final_dyn_rank" if n==54 else "final_rank") for i in range(56000,56030)]
    print(n,"rank counts", {r:ranks.count(r) for r in sorted(set(ranks))})

# Repair using only current edge and observed anchor pairs. Assume a rank-two rotation.
def repair(cur,x,y):
    pred=x@cur.T
    plane=np.linalg.svd(y-pred,full_matrices=False)[2][:2].T
    u,_,vt=np.linalg.svd((y@plane).T@(pred@plane))
    left=plane@(u@vt-np.eye(2))
    right=cur.T@plane
    return left,right
def test(seed,theta,noise):
    rng=np.random.default_rng(seed)
    q=lambda:np.linalg.qr(rng.normal(size=(16,16)))[0]
    gold=[q() for i in range(4)]
    gold.append(gold[2]@gold[1]@gold[0]@gold[3].T)
    bad=int(rng.integers(5))
    rot=np.eye(16)
    c,s=np.cos(theta),np.sin(theta)
    rot[:2,:2]=[[c,-s],[s,c]]
    basis=q()
    edges=gold.copy()
    edges[bad]=basis@rot@basis.T@gold[bad]
    x=rng.normal(size=(8,16))
    x/=np.linalg.norm(x,axis=1,keepdims=True)
    ys=[x@m.T+noise*rng.normal(size=(8,16))/4 for m in gold]
    picked=int(np.argmax([np.linalg.norm(y-x@m.T) for y,m in zip(ys,edges)]))
    before=edges[picked]
    left,right=repair(before,x,ys[picked])
    delta=left@right.T
    assert np.linalg.norm(delta)>1e-8
    branch=before+delta
    rollback=np.linalg.norm(branch-delta-before)/np.linalg.norm(before)
    xt=rng.normal(size=(200,16))
    xt/=np.linalg.norm(xt,axis=1,keepdims=True)
    def loss():
        return np.mean(np.linalg.norm(xt@(edges[2]@edges[1]@edges[0]-edges[4]@edges[3]).T,axis=1))
    pre=loss()
    edges[picked]=branch
    return picked==bad,pre,loss(),rollback
for noise in [0,.02,.10]:
    for theta in [.2,.5,1.]:
        a=np.array([test(i,theta,noise) for i in range(57000,57100)])
        print("noise",noise,"angle",theta,"localization, pre/post L2",a.mean(0)[:3],"max rollback",a[:,3].max())

# R17: distinguish pre-existing error from movement due to the edit.
s=sources[54].replace("misinfo_blocked = True", """return _eval(M0),_eval(M_naive),_eval(M_cov),[np.linalg.norm(K[1:]@(m-M0).T,axis=1).mean() for m in (M_naive,M_cov)]""")
print("R17 baseline/naive/cov target and other error, other movement",run(s,"run_r17_self_correcting"))

# Matched streams for the copy-vote model. Compute exponential averages by slot.
def evidence(seed):
    rng=np.random.default_rng(seed)
    def unit(n):
        x=rng.normal(size=(n,16))
        return x/np.linalg.norm(x,axis=1,keepdims=True)
    k,v=unit(10),unit(10)
    r=rng.random(100000)
    idx=np.where(r<.05,rng.integers(6,size=len(r)),6+rng.integers(4,size=len(r)))[r<.45]
    votes=rng.random((len(idx),3))<np.where(idx<6,.8,.2)[:,None]
    copy=rng.random((len(idx),2))
    def score(mask,alpha):
        ids=idx[mask]
        weights=alpha*(1-alpha)**np.arange(len(ids)-1,-1,-1)
        m=(v.T*np.bincount(ids,weights=weights,minlength=10))@k
        pred=k@m.T
        cos=np.sum(pred*v,axis=1)/np.maximum(np.linalg.norm(pred,axis=1),1e-12)
        return cos[:6].mean(),cos[6:].mean()
    out=[]
    for rho in (.5,.8,.95):
        tally=votes[:,0].astype(int)+np.where(copy<rho,votes[:,:1],votes[:,1:]).sum(1)
        out.append([score(tally>=2,.002),score(tally>=(3 if rho>.7 else 2),.002/(1+2*rho))])
    return out
a=np.array([evidence(i) for i in range(58000,58030)])
for rho,z in zip((.5,.8,.95),a.transpose(1,0,2,3)):
    print("copy probability",rho,"mean true and false cosine majority vs adjusted",z.mean(0),"true wins",sum(z[:,1,0]>z[:,0,0]))
