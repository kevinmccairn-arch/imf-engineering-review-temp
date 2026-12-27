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
    parent="1aa73c39b7ad7f467ccc49e2448dd4f936825585"
    rev="2a77236314833c9928b90b16ff48351d6d571d94"
    expected="97b544c2fd275022820573acd85e56980cee1b75dcccf5930a3558542fb32fc8"
    n=118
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
    worker="""
import os,sys,json,numpy as np,research_round118 as r
mode,vid=sys.argv[1],int(sys.argv[2])
q=[1.,0.,0.,0.]
X=np.eye(4)[np.repeat(np.arange(8)%4,2)]
Y=(.8 if mode=='stale' else .3)*X
original=os.replace
def replace(src,dst,*a,**kw):
    original(src,dst,*a,**kw)
    if str(dst).endswith(mode): os._exit(73)
os.replace=replace
print(json.dumps(r._integrated_worker('led.db','pub.db','idx.npz','mem.json','s',f'doc:v{vid}',0,vid,f'h{vid}',q,X.tolist(),Y.tolist(),np.repeat(np.arange(8),2).tolist(),q)))
"""
    for cut in ('mem.json','idx.npz','normal','stale'):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            for f in ('manifold_v1.py','manifold_v2.py','research_round118.py'):
                (root/f).write_bytes(get(f))
            from manifold_v1 import RollingIndexMigrator
            import manifold_v2 as v
            mig=RollingIndexMigrator()
            mig.mu_nat,mig.sd_nat,mig.mu_mig,mig.sd_mig=0.,1.,0.,1.
            z=np.zeros((8,4),np.float32)
            path=root/'idx.npz'
            v.ImmutableIndexStoreV2(mig,z,z.copy(),np.zeros(8,bool)).save_checkpoint(path)
            for i,mode in enumerate([cut,'retry' if cut!='stale' else 'stale']):
                vid=2 if cut=='stale' and i==0 else 1
                p=subprocess.run([sys.executable,'-B','-c',worker,mode,str(vid)],cwd=root,stdout=subprocess.PIPE,text=True,timeout=30)
                assert p.returncode==(73 if mode.endswith(('json','npz')) else 0)
                st=v.ImmutableIndexStoreV2.load_checkpoint(path)
                mv=v.VersionedProvisionalMemoryV2.load_state(json.loads((root/'mem.json').read_text()))
                rec=v.PublicationJournal(root/'pub.db',session_id='s').list_records()
                print(cut,vid,p.stdout.strip() or 'exit 73','memory',mv.mem[0,0],'index',st._Y[0,0],'version',st._version,'journal vids',[a['vid'] for a in rec])
