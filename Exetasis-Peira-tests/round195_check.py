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
    first='cb780c24048b486b73f2a1d116694178b4022fd0'
    final='6f725ac2120c473d5c7832ac674fcbf8357a64d4'
    items=[('195',first,'371945adedfab1642648929aa8f58d553ad264a5'),('195_part2',final,first)]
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

            wh=digest(get("round195_worker.py"))
            print("worker",wh,"script",digest(script))
            assert wh==j.get('worker_sha256',wh)
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round195_worker','round194_worker','round193_worker','round192_worker','round191_worker','round190_worker','round189_worker','round185_worker','round184_worker','round183_worker','round182_worker','round181_worker','research_round181_part6','round186_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)




        import ast, inspect
        from unittest.mock import patch

        import round195_worker as w
        tree=ast.parse(get('research_round195.py'))
        tree.body=[x for x in tree.body if not (isinstance(x,ast.ImportFrom) and x.module.startswith('scipy'))]
        env={'__name__':'cpu','__file__':str(root/'research_round195.py')}
        exec(compile(tree,'research_round195.py','exec'),env)
        print(env['test_1_and_2_refusal_and_outcomes']())
        print(env['test_4_all_memmap_controls'](root))
        print(env['test_5_ranking_boundaries']())
        import threading
        small=env.copy()
        run='test_3_interval_bound_64k'
        exec(ast.unparse(tree).replace('64000','4000'),small)
        original=w.AuthBoundCompactCacheV195.query_dual_channel_authoritative
        injected=[]
        lock=threading.Lock()
        def control(*args,**kwargs):
            response=original(*args,**kwargs)
            with lock:
                if not injected and kwargs['expected_gen']==2 and response[-1] is None:
                    injected.append(True)
                    a,d,c,g,ar,mv,rr,_=response
                    return a,d,c[:0],g,ar,mv,rr,'generation_mismatch'
            return response
        sub=root/'control'
        sub.mkdir()
        with patch.object(w.AuthBoundCompactCacheV195,'query_dual_channel_authoritative',control):
            print('one refusal retaining both channels and metadata',small[run](sub))
        assert len(injected)==1
        sub=root/'full'
        sub.mkdir()
        print('unmodified dynamic run',env[run](sub))
