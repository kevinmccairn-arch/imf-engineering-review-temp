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
    parent="65f3b63edb461d97e1c619bb441987572d0770ce"
    first="7567beb20f2bf7c2a1c1327c3c69a619f8064ac7"
    last="5b25de4a24ae85a987538ca71e11e7665cba8fe8"
    sh="18d8bdb6fdf60e28b967a56be2e4a899a347a9892c3647cf31606fd38b4b420d"
    wh="25cfe863c32e8159bd5f2916e2377eec11b3a3cc80149da6919d83783853dc02"
    items=[("140",first,parent,sh,"1487314884da10b749c8fdc48b90daaf8963ab79ae422844ffe989575380f099","731e38db4c252089efcb3b447988981814ab67068378ddeffc5c13e57cdcff63"),
           ("140",last,first,sh,wh,"918200e015957500fb0409ed08688e5756f9a2687b79a7d55ac76971739380ed"),
           ("140_part2",last,first,"b596f99491deb73bb0024e2f2d4e62c06884dc769804091d400bc24a068326e2",wh,"ae28644170bcd65b92a1e683a7e9b46c728dcb3ac6b23aae8a5431fdd144d6e3")]
    print(sys.platform,sys.version,np.__version__,os.getenv('OPENBLAS_NUM_THREADS'))
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        for n,rev,parent,script_hash,worker_hash,expected in items:
            base=f"runs_v3/research_round{n}/"
            raw=get(base+"results.json")
            j=json.loads(raw)
            name=f"research_round{n}.py"
            script=get(name)
            assert git("rev-parse",rev+"^").decode().strip()==j["commit"]==parent
            assert digest(raw)==expected==get(base+"MANIFEST.sha256").decode().split()[0]
            assert digest(script)==j["script_sha256"]
            print(n,"verified parent, manifest, script and result")
            assert digest(script)==script_hash
            parent=rev
            assert digest(get('round140_worker.py'))==worker_hash==j['worker_sha256']
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round134_worker','round135_worker','round136_worker','research_round126','round140_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import research_round140 as p, research_round140_part2 as q, inspect
        print(p.run_2_nonzero_origins_with_predecessors())
        print(q.run_4_evidence_revalidation())
        child="""
import numpy as np,os,sys,json
from round140_worker import unified_staged_worker_v140
args=json.load(sys.stdin)
def stop(name):
    if name==sys.argv[1]: os._exit(73)
unified_staged_worker_v140(*args,hook=stop)
"""
        def windows_exit(args,cut_stage,exit_code=73):
            return subprocess.run([sys.executable,'-B','-c',child,cut_stage],cwd=root,
                input=json.dumps(args,default=lambda v:v.tolist()),text=True,timeout=30).returncode
        import concurrent.futures as cf
        def batch(pair):
            bad,corr=pair
            code=inspect.getsource(p.run_1_3_crossed_16x30_matrix)
            code=code.replace('("empty", "negative")',repr((bad,))).replace('("reversal", "forward")',repr((corr,)))
            code=code.replace('if ok:',"""expected=np.zeros((4,4))
                        expected[1,1]=.3
                        db=sqlite3.connect(a[2])
                        records=db.execute('select idempotency_key,version,payload_hash from publications order by version').fetchall()
                        db.close()
                        ok=ok and np.array_equal(mv.mem,expected) and np.array_equal(st._Y,expected.astype(np.float32)) and len(records)==len(st._committed_keys)==3 and records[0][0]=='succ' and records[2][0]=='other' and all(st._committed_keys[k]==(v,h) for k,v,h in records)
                        if ok:""")
            env=dict(vars(p),_fork_exit_v140=windows_exit)
            exec(code,env)
            return env['run_1_3_crossed_16x30_matrix']()
        with cf.ThreadPoolExecutor(4) as pool:
            for result in pool.map(batch,[(b,c) for b in ('empty','negative') for c in ('reversal','forward')]):
                print(result)
