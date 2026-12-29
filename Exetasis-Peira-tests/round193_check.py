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
    first='2bb0fbcde449e6c69b82f0b1034d4dfdbe601462'
    final='be55e37684131263f632d3594820a1f2db0d1219'
    items=[(n,first,'071321df687db93f011de9a989f63a4f97cb569c') for n in ['193','193_part2']]
    items.append(('193_part3',final,first))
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

            wh=digest(get("round193_worker.py"))
            print("worker",wh,"script",digest(script))
            assert wh==j.get('worker_sha256',wh)
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round193_worker','round192_worker','round191_worker','round190_worker','round189_worker','round185_worker','round184_worker','round183_worker','round182_worker','round181_worker','research_round181_part6','round186_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)




        import ast, inspect
        from unittest.mock import patch
        import round192_worker as w
        tree=ast.parse(get('research_round193.py'))
        tree.body=[node for node in tree.body if not
            (isinstance(node,ast.ImportFrom) and node.module.startswith(('scipy','research_round184')))
            and not (isinstance(node,ast.Import) and node.names[0].name=='torch')]

        tree.body=[x for x in tree.body if not getattr(x,'decorator_list',[])]
        env={'__name__':'cpu','__file__':str(root/'research_round193.py')}
        exec(compile(tree,'research_round193.py','exec'),env)
        for name in ('test_1_req_id_and_negatives','test_2_exact_auth_rev'):
            print(name,env[name]())
        print('owners',env['test_4_mmap_ownership'](root))
        import research_round193_part3 as r
        import round193_worker as w
        import threading
        small=vars(r).copy()
        run='test_3_gen_mv_ar_allowlist'
        exec(inspect.getsource(small[run]).replace('64_000','800'),small)
        original=w.AuthBoundCompactCacheV193.query_dual_channel_authoritative
        saved=[]
        lock=threading.Lock()
        def control(*args,**kwargs):
            response=original(*args,**kwargs)
            with lock:
                if not saved and response[-1] is None and 2 in response[2]:
                    saved.append(response)
                if len(saved)==1 and kwargs['expected_gen']==2 and response[-1] is None:
                    saved.append(kwargs.copy())
                    return saved[0]
            return response
        sub=root/'control'
        sub.mkdir()
        with patch.object(w.AuthBoundCompactCacheV193,'query_dual_channel_authoritative',control):
            print('one substituted old snapshot',small[run](sub))
        assert len(saved)==2
        print('requested gen, mv, min_ar',*[saved[1][x] for x in ('expected_gen','expected_membership_ver','min_auth_rev')])
        print('substituted gen, mv, ar, combined',saved[0][3],saved[0][5],saved[0][4],saved[0][2])
        sub=root/'full'
        sub.mkdir()
        print('unmodified dynamic run',r.test_3_gen_mv_ar_allowlist(sub))
