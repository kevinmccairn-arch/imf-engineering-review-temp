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
    parent="df656c97b327c7ae01a24d14eb7c313659f70c23"
    items=[("139","d586610efa9183875017d055308e859bb649e3ef","f8808cafb25a86227c2367d6193c7e7c46a3bafca4b48bb9624052a2a5901886"),
           ("139_part2","65f3b63edb461d97e1c619bb441987572d0770ce","f8450f5a9bebd0915b65eece8f43093309db0612d80bf11d6515a8537f1a021b")]
    hashes=["a46a0adcc2662a94abe5b469113096a1985828042a7749418cebbf7ef9040cff","051de27ea10ed87d2c176862979ba1f3ee2f2d61e099570a40cb977cd033c532"]
    print(sys.platform,sys.version,np.__version__,os.getenv('OPENBLAS_NUM_THREADS'))
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        for n,rev,expected in items:
            base=f"runs_v3/research_round{n}/"
            raw=get(base+"results.json")
            j=json.loads(raw)
            name=f"research_round{n}.py"
            script=get(name)
            assert git("rev-parse",rev+"^").decode().strip()==j["commit"]==parent
            assert digest(raw)==expected==get(base+"MANIFEST.sha256").decode().split()[0]
            assert digest(script)==j["script_sha256"]
            print(n,"verified parent, manifest, script and result")
            assert digest(script)==hashes.pop(0)
            parent=rev
            assert digest(get('round139_worker.py'))=='3ef4355c29b8f66e4eae65a2b776c1c3de406f143c6ad16cdfbd22f3d3844326'
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round134_worker','round135_worker','round136_worker','research_round126','round139_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        # Diagnostic only. Rewrite just the extracted copy before importing the worker.
        path=root/'round139_worker.py'
        code=path.read_text()
        start=code.index('        # Mark affected successors')
        middle=code.index('        # Restore memory atomically',start)
        end=code.index('        # #3: Durable',middle)
        mem=code[middle:end]
        code=code[:start]+code[end:]
        pos=code.index('        _drain_pending_repairs(ss, owner_sid')
        code=code[:pos]+mem+code[pos:]
        pos=code.index('        self.conn.commit()',code.index('    def put_pending_repair('))
        code=code[:pos]+"""        for pid in record['needs_revalidation']:
            self.conn.execute("UPDATE proposals SET status='needs_revalidation' WHERE prop_id=?", (pid,))
"""+code[pos:]
        path.write_text(code)
        print('Temporary intent + successor status transaction before memory replacement')
        import research_round139_part2 as p,inspect
        child="""
import numpy as np,os,sys,json
from round139_worker import unified_staged_worker_v139
args=json.load(sys.stdin)
def stop(name):
    if name==sys.argv[1]: os._exit(73)
unified_staged_worker_v139(*args,hook=stop)
"""
        def windows_exit(args,cut_stage,exit_code=73):
            return subprocess.run([sys.executable,'-B','-c',child,cut_stage],cwd=root,
                input=json.dumps(args,default=lambda v:v.tolist()),text=True,timeout=30).returncode
        p._fork_exit_v139=windows_exit
        src=inspect.getsource(p.run_4_migration_with_real_exits)
        src=src.replace('n_cases = 120','n_cases = 32').replace('i % 2 == 0','(i // 4) % 2 == 0').replace('(i // 2) % 2','(i // 8) % 2')
        src=src.replace('if ok:',"""ok = ok and j_cnt == 3\n            print(i,cut,bad_kind,corr_kind,ec,ok,st._version,j_cnt,float(st._Y[affected_fid,affected_fid]),flush=True)
            if ok:""")
        exec(src,vars(p))
        print(p.run_4_migration_with_real_exits())
