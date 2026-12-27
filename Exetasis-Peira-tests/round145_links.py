"""Pass the Git repository path. The tests run against archived source in a temporary store."""
import sys, subprocess, tempfile, json, sqlite3, contextlib, hashlib
from pathlib import Path
import numpy as np

child="""
import os,sys,json,numpy as np,research_round145 as q
a,pid,sign=json.load(sys.stdin)
worker=q.unified_staged_worker_v145
def cut(*args,**kwargs):
    result=worker(*args,**kwargs)
    print(result['decision'],flush=True)
    os._exit(73)
q.unified_staged_worker_v145=cut
ids=np.repeat(np.arange(32),2)
X=np.eye(4)[ids%4]
x=X[0]
q.unified_staged_worker_v145(*a,'S',pid,0,2,1,x,sign*.3*x,X,2*X if sign>0 else 0*X,ids)
"""
with tempfile.TemporaryDirectory() as td:
    root=Path(td)
    for name in ['round134_worker','round135_worker','round136_worker','research_round126','round145_worker','research_round124','manifold_v1','manifold_v2','research_round145','research_round145_part2']:
        (root/(name+'.py')).write_bytes(subprocess.check_output(['git','-C',sys.argv[1],'show','f9e77d0aa50928967c91fc3c61f03afb75074e3d:'+name+'.py']))
    sys.path.insert(0,td)
    import research_round145 as p, research_round145 as q
    import round145_worker as w
    a,ids,X,Y,x=p._setup_damaged(root,"links","links")
    proof=hashlib.sha256(b"audit_proof_0.125").hexdigest()
    def repair(key):
        return w.reconstruct_origin_verified_v145(*a[1:],"S",0,.125*x,key)
    def state():
        m=w.VersionedProvisionalMemoryV2.load_state(json.loads(Path(a[4]).read_text()))
        st=w.ImmutableIndexStoreV2.load_checkpoint(a[3])
        return float(m.mem[0][0]),float(st._Y[0,0]),st._version
    repair(proof)
    for pid,sign in [('r_harm',-1),('r_help',1)]:
        proc=subprocess.run([sys.executable,"-B","-c",child],cwd=td,input=json.dumps([a,pid,sign]),capture_output=True,text=True)
        assert proc.returncode==73,proc.stderr
        with contextlib.closing(sqlite3.connect(a[1])) as db:
            print("exit",proc.returncode,pid,proc.stdout.strip(),db.execute("select status from proposals where prop_id=?",(pid,)).fetchall(),"link tables",db.execute("select count(*) from sqlite_master where name='replacement_links'").fetchone()[0],state())

# Estimate a feasible range for constant extra memory, assuming a monotone single-pass boundary.
lo,hi=0,float("inf")
for part in [2,3]:
    path=f"runs_v3/research_round145_part{part}/results.json"
    data=json.loads(subprocess.check_output(["git","-C",sys.argv[1],"show","f9e77d0aa50928967c91fc3c61f03afb75074e3d:"+path]))
    sweep=next(v for k,v in data.items() if k.endswith("_sweep"))
    size=4*sweep["N"]*sweep["d"]
    rows=sweep["rows"]
    print("FP32 MiB",size/2**20,"cap, passes, p50 and p95 ratios FP32/fused")
    for cap in sweep["caps"]:
        fp,fi=sorted([r for r in rows if r["memory_max"]==cap],key=lambda r:r["mode"])
        passes=fp["read_bytes_MB"]*1e6/size
        margin=int(cap[:-1])-size/2**20
        if passes>1.01: lo=max(lo,margin)
        elif passes>=.99: hi=min(hi,margin)
        print(cap,*(round(z,3) for z in (passes,fp["p50_ms"]/fi["p50_ms"],fp["p95_ms"]/fi["p95_ms"])))
    print("cumulative overhead bounds MiB",lo,hi)
