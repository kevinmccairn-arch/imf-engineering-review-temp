"""Run with NumPy and a Git checkout of Exetasis-Peira as the first argument."""
import contextlib, hashlib, io, json, os, subprocess, sys, tempfile, types, unittest
from pathlib import Path
import numpy as np

def git(*args):
    return subprocess.check_output(["git","-C",sys.argv[1],*args])

def get(path):
    return git("show",rev+":"+path)

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

if __name__ == "__main__":
    wh="fcb1a587b1134f0d9b9f8c8196c95e4d3c2d0286103e793ecc9834f970253c88"
    chain=["2cf258597b5fdf774b1fa899239e83d0c439373a","7b71d7ef327f6eccb4aa838ff637b7687b5b02a6","14a9f2afb230e0fca9b3205ea56b110a8e29bdae"]
    items=[(name,chain[i],chain[i-1]) for name,i in zip(["175","175_part2","175_part3"],[1,1,2])]
    print(sys.platform,sys.version,np.__version__,os.getenv('OPENBLAS_NUM_THREADS'))
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        for n,rev,parent in items:
            base=f"runs_v3/research_round{n}/"
            raw=get(base+"results.json")
            j=json.loads(raw)
            name=f"research_round{n}.py"
            script=get(name)
            assert git("rev-parse",rev+"^").decode().strip()==j["commit"]==parent
            print(digest(raw))
            for line in get(base+"MANIFEST.sha256").decode().splitlines():
                h,file=line.split()
                assert digest(get(base+file))==h
            assert digest(script)==j["script_sha256"]
            print(n,"verified parent, manifest, script and result")

            parent=rev
            assert digest(get('round175_worker.py'))==wh==j.get('worker_sha256',wh) and j['all_ok']
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round175_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import research_round158 as p, round175_worker as w
        import sqlite3, threading, concurrent.futures


        import research_round175 as r
        for fn in [r.test_item1_mandatory_authority,r.test_item2_revision_reconciliation]:
            d=root/fn.__name__
            d.mkdir()
            result=fn(d)
            print(fn.__name__,result)
            assert result['ok']
        # Omit only the unrelated Linux dataset loader for the Windows synthetic fixture.
        part=root/'research_round175_part2.py'
        part.write_bytes(part.read_bytes().replace(b'from research_round150_part5 import _load_real_100k_and_1000q',b''))
        import research_round175_part2 as q
        print("upstream live",q._test_live_7_3_and_fault_controls())
        class Swap(w.AuthBoundCompactCacheV175):
            def query_with_meta(self,*args,**kwargs):
                ids,g,ar,rv,reason=super().query_with_meta(*args,**kwargs)
                if kwargs.get('k')==7 and len(ids)>1:
                    print('forced swap',ids[:2])
                    ids=ids.copy()
                    ids[[0,1]]=ids[[1,0]]
                    rv[0],rv[1]=rv[1],rv[0]
                return ids,g,ar,rv,reason
        q.AuthBoundCompactCacheV175=Swap
        print("live with swapped active ranking",q._test_live_7_3_and_fault_controls())
        q.AuthBoundCompactCacheV175=w.AuthBoundCompactCacheV175
        def trial(label,cache,n):
            class Observed(cache):
                calls=0
                errors=0
                def query_with_meta(self,*args,**kwargs):
                    ids,g,ar,rv,reason=super().query_with_meta(*args,**kwargs)
                    # Worker 0 toggles only A. In S at store A, revisions 3,5,... block ID 0.
                    if kwargs['expected_store_id']=='store-A' and args[3]=='S' and ar>=3 and ar%2 and reason is None:
                        with lock:
                            Observed.calls+=1
                            if label=='injected':
                                ids=np.array([0])
                                rv=[1]
                            Observed.errors+=int(0 in ids)
                    return ids,g,ar,rv,reason
            lock=threading.Lock()
            d=root/label
            d.mkdir()
            r.AuthBoundCompactCacheV175=Observed
            res=r.test_item3_concurrent_10k(d,total_calls=n)
            print(label,res,'independent revoked checks',Observed.calls,'violations',Observed.errors)
            r.AuthBoundCompactCacheV175=w.AuthBoundCompactCacheV175
        trial('injected',w.AuthBoundCompactCacheV175,800)
        print('zero-loss 95% upper',1-.05**(1/442),'Hit@10',403/812)
        trial('original',w.AuthBoundCompactCacheV175,10000)
