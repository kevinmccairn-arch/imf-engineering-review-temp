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
    rev='071321df687db93f011de9a989f63a4f97cb569c'
    items=[(n,rev,'e9cd0f89aee1177607f42b6e0fe2975ab996834f') for n in ['192','192_part2','192_part3']]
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

            wh=digest(get("round192_worker.py"))
            print("worker",wh,"script",digest(script))
            assert wh==j.get('worker_sha256',wh)
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round192_worker','round191_worker','round190_worker','round189_worker','round185_worker','round184_worker','round183_worker','round182_worker','round181_worker','research_round181_part6','round186_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)




        import ast, inspect
        from unittest.mock import patch
        import round192_worker as w
        tree=ast.parse(get('research_round192.py'))
        tree.body=[node for node in tree.body if not
            (isinstance(node,ast.ImportFrom) and node.module.startswith(('scipy','research_round184')))
            and not (isinstance(node,ast.Import) and node.names[0].name=='torch')]
        tree.body=[x for x in tree.body if x.lineno < 345]
        env={'__name__':'cpu','__file__':str(root/'research_round192.py')}
        exec(compile(tree,'research_round192.py','exec'),env)
        for name in ('test_1_availability_gate','test_2_raw_validator'):
            print(name,env[name]())
        print('owners',env['test_4_complete_ownership'](root))
        owner=bytearray(512)
        print('shared exporter and one-byte view',w.unique_backing_bytes_v192([np.frombuffer(owner,dtype=np.uint8) for _ in range(2)]),w.unique_backing_bytes_v192(memoryview(owner)[:1]))
        run='test_3_concurrent_live_mutations'
        small=env.copy()
        exec(compile(ast.unparse(tree).replace('64000','800'),'short','exec'),small)
        original=w.AuthBoundCompactCacheV192.query_dual_channel_authoritative
        def future_revision(*args,**kwargs):
            a,d,c,g,ar,mv,rv,reason=original(*args,**kwargs)
            return a,d,c,g,ar+1000 if 2 not in c else ar,mv,rv,reason
        sub=root/'control'
        sub.mkdir()
        with patch.object(w.AuthBoundCompactCacheV192,'query_dual_channel_authoritative',future_revision):
            print('post-revocation revision +1000',small[run](sub))
        sub=root/'full'
        sub.mkdir()
        print('unmodified dynamic run',env[run](sub))
