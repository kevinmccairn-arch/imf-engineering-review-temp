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
    parent="3fafac470ef4d8c52843f60fc0a08b27195482ef"
    rev="6eddd54a07dfac42fcfad8823029a8d614b2ec50"
    expected="c6bb0649ffbf828443d084baaa8bcfc6f0d1fab8ee6cd3a1c3737dac3ca07db4"
    n=116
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
        for f in ("manifold_v1.py","manifold_v2.py","research_round116.py"):
            (root/f).write_bytes(get(f))
        mig=RollingIndexMigrator()
        mig.mu_nat,mig.sd_nat,mig.mu_mig,mig.sd_mig=0.,1.,0.,1.
        z=np.zeros((8,4),np.float32)
        Store=v.ImmutableIndexStoreV2
        for f in ["idx","branches"]:
            Store(mig,z,z.copy(),np.zeros(8,bool)).save_checkpoint(root/f)
        # Equal array contents, distinct request identities, two writers from same parent.
        p=root/"branches"
        a,b=Store.load_checkpoint(p),Store.load_checkpoint(p)
        for store,key in [(a,"A"),(b,"B")]:
            store.publish_batch_idempotent(np.array([0]),np.ones((1,4)),idempotency_key=key,payload_hash=key)
            print("writer",key,"save returned",store.save_checkpoint(p))
        print("durable keys",sorted(Store.load_checkpoint(p)._committed_keys))
        # Pause both OS workers after their log absence checks but before append.
        worker="""import research_round116 as r,sys,builtins
gap=sys.argv[1]=="gap"
def barrier(file,mode,*args,**kwargs):
    if mode=="a":
        print("ready",flush=True)
        input()
    return builtins.open(file,mode,*args,**kwargs)
r.open=barrier
r._idempotent_worker("led.db","idx","mem","log","test","doc",0,1,"same",[1.,0.,0.,0.],True,gap)
"""
        cmd=[sys.executable,"-B","-c",worker]
        assert subprocess.run(cmd+["gap"],cwd=td).returncode==73
        procs=[subprocess.Popen(cmd+["retry"],cwd=td,text=True,stdin=subprocess.PIPE,stdout=subprocess.PIPE) for _ in range(2)]
        for proc in procs:
            assert proc.stdout.readline().strip()=="ready"
        for proc in procs:
            proc.communicate(chr(10),timeout=30)
            assert proc.returncode==0
        print("concurrent recovery version, reservations, records",Store.load_checkpoint(root/"idx")._version,
              len(v.RiskBudgetLedger(root/"led.db",session_id="test").reservations),len((root/"log").read_text().splitlines()))
    # Interval test at default vs actual first reservation. Construct t=2.5, df=4.
    err=np.arange(-2.,3.)
    values=.15+err+2.5*err.std(ddof=1)/np.sqrt(5)
    for alpha in [.05,.025]:
        print("alpha",alpha,v.verify_probe_only_interval_bound(np.ones(1),np.zeros(1),np.array([.3]),np.ones((5,1)),values[:,None],np.arange(5),alpha=alpha))
    # Per-fact agreement by age. Score even delayed out-of-order labels
    # using the stored issue-time sign. Only fresh labels advance state.
    import math
    def temporal(seed,streams):
        rng=np.random.default_rng(seed)
        out=[]
        for _ in range(streams):
            phases=rng.integers(0,1000,4)
            periods=[150,750,150,750]
            pending={}
            last={}
            state={}
            losses=[[] for _ in range(4)]
            for t in range(1200):
                for f,issued,y,old,key in pending.pop(t,[]):
                    if key is not None:
                        r,n=state.get(key,(0.,8))
                        state[key]=(r+(2*old-1)*(2*y-1),n+1)
                    if f not in last or last[f][0]<issued: last[f]=(issued,y)
                f=int(rng.choice(4,p=[.4,.4,.1,.1]))
                y=float(((t+phases[f])//periods[f])%2==0)
                obs=y if rng.random()>.10 else 1-y
                old=.5
                key=None
                decay=pred=.5
                if f in last:
                    ts,old=last[f]
                    age=t-ts
                    key=f,age//50
                    r,n=state.get(key,(0.,8))
                    pred+=(old-.5)*r/n
                    decay+=(old-.5)*math.exp(-age/250)
                if t>=100: losses[f].append([(decay-y)**2,(pred-y)**2])
                if rng.random()<.25:
                    pending.setdefault(t+int(rng.choice([20,80,180])),[]).append((f,t,obs,old,key))
            out.append(losses)
        for f in range(4):
            vals=np.array([np.mean(row[f],0) for row in out])
            print(seed,f,"pooled decay/age",np.mean(np.vstack([row[f] for row in out]),0),"age stream mean, 1.96 SE",vals[:,1].mean(),1.96*vals[:,1].std(ddof=1)/np.sqrt(streams))
    temporal(116599,40)
    temporal(117500,100)
