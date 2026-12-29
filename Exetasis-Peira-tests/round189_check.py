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
    chain='ecafa9f7575cb7983dff0974dedf2fe01bd550f1 b80e3c891ff18db645228252f24d659d209c895d fc8357ea9e4c7bfdf7c0bf25933eace23d7650f2 c3c8e07dde8d080bb0e7b4a1e9319d2802be09c9 174ae84a6ed82768ca8282cd6588b3809f216a3a'.split()
    items=[(n,chain[i],chain[i-1]) for n,i in zip('188_part5 188_part6 189_phase1 189_phase2 189_part3 189_part4'.split(),[1,1,2,2,3,4])]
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

            wh=digest(get("round189_worker.py" if n.startswith("189") else "round186_worker.py"))
            print("worker",wh,"script",digest(script))
            assert wh==j.get('worker_sha256',wh)
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round189_worker','round185_worker','round184_worker','round183_worker','round182_worker','round181_worker','research_round181_part6','round186_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)

        import round189_worker as w, research_round189_phase1 as r, research_round189_part4 as b
        r.OUT_DIR=root/'r'
        r._git_head=lambda:chain[1]
        assert r.main()==0
        for ids,revs in [([2,1,0],[1,0,0]),([2,0,1],[99,99,99]),([2],[1]),([2,0,9999],[1,0,0])]:
            print('expected [2,0,1] revs [1,0,0], supplied',ids,revs,w.validate_live_response_v189(ids,revs,1,1,1,'A','A',1,1,1,2,set()))
        rng=np.random.default_rng(189)
        from itertools import combinations
        for i in range(2000):
            scores=rng.integers(-2,3,9)
            am=rng.random(9)<.4
            em=rng.random(9)<.6
            k=i%10+1
            quota=int(rng.integers(k+1))
            order=[int(j) for j in np.lexsort((np.arange(9),-scores)) if em[j]]
            ref=next(list(c) for c in combinations(order,min(k,len(order))) if sum(am[list(c)])>=min(quota,(em&am).sum()))
            assert w.select_protected_score_merged_v189(scores,am,quota,k,em)==ref
        print('valid masked subset oracle 2000/2000')
        for mask in [np.array([True]),np.array([0,np.nan,0])]:
            print('mask',mask,'selected',w.select_protected_score_merged_v189(np.arange(3),np.ones(3,bool),1,3,mask))
        cache=b.AuthBoundCompactCacheV189()
        cache._direct=np.zeros(4096,np.uint8)
        print('injected direct 4096',cache.backing_ownership_bytes())
        backing=bytearray(512)
        cache._views=[np.frombuffer(backing,dtype=np.uint8) for _ in range(2)]
        print('plus shared 512, total',cache.backing_ownership_bytes())
        b.OUT_DIR=root/'b'
        b._git_head=lambda:chain[3]
        print('part 4 exit',b.main())
