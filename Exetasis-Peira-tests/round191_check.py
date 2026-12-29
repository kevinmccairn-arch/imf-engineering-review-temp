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
    chain='919b5f814968fb8ba6d960ba836178784bf36ac8 77941b8dfe6189fda835c0b1aee53cf5bf2e6964 d93d79ae6a5619d3f301762390378593b6b503a0 e9cd0f89aee1177607f42b6e0fe2975ab996834f'.split()
    items=[(n,chain[i],chain[i-1]) for i,n in enumerate(['191','191_part2','191_part3'],1)]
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

            wh=digest(get("round191_worker.py"))
            print("worker",wh,"script",digest(script))
            assert wh==j.get('worker_sha256',wh)
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round191_worker','round190_worker','round189_worker','round185_worker','round184_worker','round183_worker','round182_worker','round181_worker','research_round181_part6','round186_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)



        import ast, inspect
        from unittest.mock import patch
        import round191_worker as w
        import research_round191_part3 as r
        tree=ast.parse(get('research_round191.py'))
        tree.body=[node for node in tree.body if
            (isinstance(node,ast.ImportFrom) and node.module in ('__future__','typing','round191_worker','research_round158'))
            or (isinstance(node,ast.FunctionDef) and node.name.startswith(('test_1','test_2')))]
        env=globals().copy()
        exec(compile(tree,'research_round191.py','exec'),env)
        print('ownership',env['test_1_ownership_accounting'](root))
        print('types',env['test_2_strict_metadata_types']())
        owner=bytearray(512)
        print('two independent views of one 512-byte exporter',w.unique_backing_bytes_v191([np.frombuffer(owner,dtype=np.uint8) for _ in range(2)]))
        print('retained by single-byte memoryview',w.unique_backing_bytes_v191(memoryview(owner)[:1]))
        scope=vars(r).copy()
        exec(inspect.getsource(r.run_dynamic_64k).replace('64_000','800').replace('16_000','200'),scope)
        original=w.AuthBoundCompactCacheV191.query_dual_channel_authoritative
        def mutated(*args,**kwargs):
            a,d,c,g,ar,mv,rv,reason=original(*args,**kwargs)
            return d,a,c,float(g)+0.5,ar,mv,rv,reason
        def refuse(*args,**kwargs):
            empty=np.array([],dtype=int)
            return empty,empty,empty,-1,-1,-1,[],'unexpected'
        for label,control in [('swapped channels and fractional generation',mutated),('all refused',refuse)]:
            sub=root/label
            sub.mkdir()
            with patch.object(w.AuthBoundCompactCacheV191,'query_dual_channel_authoritative',control):
                print(label,scope['run_dynamic_64k'](sub))
        sub=root/'full'
        sub.mkdir()
        print('unmodified dynamic run',r.run_dynamic_64k(sub))
