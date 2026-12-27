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
    parent="6eddd54a07dfac42fcfad8823029a8d614b2ec50"
    rev="1aa73c39b7ad7f467ccc49e2448dd4f936825585"
    expected="fadbbc9cf41821f76d3d0d6e4629bf581a3c068f6eef5b9ffcb94a2f72e9b4ee"
    n=117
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
        for f in ("manifold_v1.py","manifold_v2.py","research_round117.py"):
            (root/f).write_bytes(get(f))
        mig=RollingIndexMigrator()
        mig.mu_nat,mig.sd_nat,mig.mu_mig,mig.sd_mig=0.,1.,0.,1.
        z=np.zeros((8,4),np.float32)
        path=root/"idx.npz"
        v.ImmutableIndexStoreV2(mig,z,z.copy(),np.zeros(8,bool)).save_checkpoint(path)
        # Same worker as R117, pause after validation but before checkpoint replace.
        worker="""import os,sys,research_round117 as r
save=os.replace
def barrier(src,dst):
    if str(dst).endswith("idx.npz"):
        print("ready",flush=True)
        input()
    return save(src,dst)
os.replace=barrier
i=int(sys.argv[1])
r._journal_worker("led.db","pub.db","idx.npz","mem.json","test","doc"+str(i),i,1,"h"+str(i),[1.,0.,0.,0.])
"""
        workers=[]
        for i in [0,1]:
            p=subprocess.Popen([sys.executable,"-B","-c",worker,str(i)],cwd=td,text=True,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
            workers.append(p)
            assert p.stdout.readline().strip()=="ready"
        for p in workers:
            p.communicate(chr(10),timeout=30)
            assert p.returncode==0
        st=v.ImmutableIndexStoreV2.load_checkpoint(path)
        mem=v.VersionedProvisionalMemoryV2.load_state(json.loads((root/"mem.json").read_text()))
        print("index version, keys, first two values",st._version,sorted(st._committed_keys),st._Y[:2,0])
        print("memory first two values",mem.mem[:2,0])
        print("journal",v.PublicationJournal(root/"pub.db",session_id="test").list_records())
    # Independent periodic hypothesis bank with unknown phase. No true periods
    # on grid. A 10 percent flip likelihood is a simulation assumption.
    periods=np.repeat(np.arange(100,901,40),32)
    phases=np.tile(np.arange(32)/32,len(periods)//32)
    times=np.arange(1200)[:,None]
    H=(((times/periods+2*phases)//1)%2==0).astype(float)
    def stream(g,regime):
        ph=g.integers(0,1000,4)
        periods=np.array([150,750,150,750]) if regime!="unseen" else np.array([215,485,215,485])
        y=((times+ph)//periods)%2==0
        if regime=="reset":
            y[600:]=~y[600:]
        if regime=="irregular":
            y=np.logical_xor.accumulate(g.random((1200,4))<1/periods,axis=0)
        weights=np.ones((4,H.shape[1]))
        last={}
        pending={}
        sums=np.zeros((4,4))
        count=np.zeros((4,1))
        for t in range(1200):
            for f,issued,obs in pending.pop(t,[]):
                weights[f]*=np.where(H[issued]==obs,.9,.1)
                weights[f]/=weights[f].sum()
                if f not in last or last[f][0]<issued: last[f]=(issued,obs)
            f=int(g.choice(4,p=[.4,.4,.1,.1]))
            truth=float(y[t,f])
            obs=truth if g.random()>.1 else 1-truth
            stamp,label=last.get(f,(t,.5))
            decay=.5+(label-.5)*np.exp(-(t-stamp)/250)
            prob=weights[f]@H[t]/weights[f].sum()
            if t>=100:
                sums[f]+=(np.array([.5,decay,prob,.5*(prob+decay)])-truth)**2
                count[f]+=1
            if g.random()<.25:
                pending.setdefault(t+int(g.choice([20,80,180])),[]).append((f,t,obs))
        return sums/count
    for case in ["original","unseen","reset","irregular"]:
        g=np.random.default_rng(118500)
        values=np.array([stream(g,case) for _ in range(60)])
        print(case,"rows hot fast/slow, rare fast/slow; neutral, decay, periodic, half blend",values.mean(0).round(5))
    # Pilot: also lower-bound the prediction using the left endpoint.
    import types,sys
    trial=types.ModuleType("left_right")
    sys.modules["left_right"]=trial
    code=get("manifold_v2.py").decode().replace("ok_a, ta, ra, ha, ma, _, wa","ok_a, ta, ra, ha, ma, ea, wa")
    code=code.replace("        if bound > slack:", """        left_drift=min(math.sqrt(max(0.,ra-rb)),float(np.linalg.norm((wa**2-wb**2)*ea/wb)))
        bound=max(bound,ta-hb*(left_drift+crit*math.sqrt(ra/nu)))
        if bound > slack:""")
    exec(code,trial.__dict__)
    X=np.linalg.qr(np.random.default_rng(116300).normal(size=(7,2)))[0]
    sizes=np.array([1,2,4,8,32,256,2048])
    ids=np.arange(7).repeat(sizes)
    g=np.random.default_rng(116301)
    g.normal(size=(500,7))
    ys=.19*X[:,0]+.04*g.normal(size=(500,7))*np.sqrt(.25+.75/sizes)
    for mod in [v,trial]:
        res=[mod.verify_probe_only_interval_bound(np.array([1.,0.]),np.zeros(1),np.array([.3]),X[ids],y[ids,None],ids,max_evals=1000) for y in ys]
        print(mod.__name__,"sample 345",res[345],"accept, p95 evals, total evals",sum(t[0]=="accept" for t in res),np.percentile([t[2] for t in res],95),sum(t[2] for t in res))
