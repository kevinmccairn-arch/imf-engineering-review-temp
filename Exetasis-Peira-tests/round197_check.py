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
    first='3a838feeda3c7b79040853090475b274c71bc77f'
    final='644416ecc1dd44ad38964896f70696ff78f92ae6'
    items=[('197',first,'6a5987ef9223101da3fa982a5fff5397ec1f27b0'),('197_part2',final,first)]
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

            wh=digest(get("round197_worker.py"))
            print("worker",wh,"script",digest(script))
            assert wh==j.get('worker_sha256',wh)
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round197_worker','round196_worker','round195_worker','round194_worker','round193_worker','round192_worker','round191_worker','round190_worker','round189_worker','round185_worker','round184_worker','round183_worker','round182_worker','round181_worker','research_round181_part6','round186_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)




        import ast, inspect
        from unittest.mock import patch

        import round197_worker as w
        tree=ast.parse(get('research_round197.py'))
        tree.body=[x for x in tree.body if not (isinstance(x,ast.ImportFrom) and x.module.startswith('scipy'))]
        env={'__name__':'cpu','__file__':str(root/'research_round197.py')}
        exec(compile(tree,'research_round197.py','exec'),env)
        print(env['test_4_order_independent_ownership'](root))
        print(env['test_5_ties_vs_reversals']())
        run=env['test_1_2_3_three_class_live_schedule']
        orig=w.AuthBoundCompactCacheV197.query_dual_channel_authoritative
        for label in ('baseline','phase C always refuses','wrong phase B reason'):
            sub=root/label
            sub.mkdir()
            calls=[]
            def control(*args,**kwargs):
                i=len(calls)
                calls.append(i)
                if (label.startswith('phase C') and 300<=i<500) or (label.startswith('wrong') and 200<=i<300):
                    return [],[],[],-1,-1,-1,[],'generation_mismatch'
                return orig(*args,**kwargs)
            with patch.object(w.AuthBoundCompactCacheV197,'query_dual_channel_authoritative',control):
                print(label,run(sub))
        import research_round197_part2 as r
        import threading
        r.OUT_DIR=root/'sidecar'
        r._git_head=lambda:final
        failures=[]
        threading.excepthook=lambda ex:failures.append((ex.exc_type.__name__,getattr(ex.exc_value,'winerror',None)))
        with contextlib.redirect_stdout(io.StringIO()):
            rc=r.main()
        print('part2',rc,failures,json.loads((r.OUT_DIR/'results.json').read_text()))
