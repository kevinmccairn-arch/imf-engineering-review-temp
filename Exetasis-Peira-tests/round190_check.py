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
    items=[('190','919b5f814968fb8ba6d960ba836178784bf36ac8','174ae84a6ed82768ca8282cd6588b3809f216a3a')]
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

            wh=digest(get("round190_worker.py"))
            print("worker",wh,"script",digest(script))
            assert wh==j.get('worker_sha256',wh)
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round190_worker','round189_worker','round185_worker','round184_worker','round183_worker','round182_worker','round181_worker','research_round181_part6','round186_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)


        import ast
        import round190_worker as w
        # Run the three CPU fixtures from the pinned script without CUDA imports.
        tree=ast.parse(script)
        tree.body=[node for node in tree.body if
            (isinstance(node,ast.ImportFrom) and node.module in ('__future__','typing','round190_worker','research_round158'))
            or (isinstance(node,ast.FunctionDef) and node.name.startswith(('test_1','test_2','test_3')))]
        env=globals().copy()
        exec(compile(tree,name,'exec'),env)
        for test in ['test_1_full_oracle','test_2_strict_masks','test_3_interval_memory_audit']:
            result=env[test](root) if test.startswith('test_3') else env[test]()
            print(test,result)
            assert result['ok']
        def check(ids,revs,gen=1,ar=1):
            return w.validate_live_response_v190(ids,revs,gen,ar,1,'A',[2,0,1],[1,0,0],'A',1,1,1)
        print('boolean metadata and values',check([2,False,True],[True,False,False],True))
        print('nonfinite authority',check([2,0,1],[1,0,0],ar=float('nan')))
        x=np.zeros(1024,dtype=np.uint8)
        for case,arrays in [('one byte',[x[:1]]),('even and odd',[x[::2],x[1::2]]),('reverse and original',[x[::-1],x]),('broadcast',[np.broadcast_to(x[:1],(4096,))])]:
            print(case,'retained',x.nbytes,'interval count',w.unique_backing_bytes_v190(arrays))
        owner=np.zeros(32,np.float32)
        print('published fixture',w.unique_backing_bytes_v190([np.zeros(16,np.float32),owner[:16],owner[8:24]]),'retained',64+owner.nbytes)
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
            assert w.select_protected_score_merged_v190(scores,am,quota,k,em)==ref
        print('valid masked subset oracle 2000/2000')
