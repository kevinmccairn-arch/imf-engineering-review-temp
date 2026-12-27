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
    parent="5b25de4a24ae85a987538ca71e11e7665cba8fe8"
    first="a30343bb3b2a09a8471d30cb4b70870e602b4763"
    second="549abb3155a5f8580fa32878809fccd55c674305"
    last="1253738d2a4652c628154f5265e20c08798db081"
    wh="091541b87c59b53dcbe39ed8a8b306227d06ee5de500c5140c4aaeed16fca20c"
    items=[("141",first,parent,"ee520d034ee948b5f4575d69f2338d9cc50ddf329c5b4e6595a08254e229637e",wh,"a15268f7cd9a7b196940b9e0fef6be5df72d9061450390e0b7c5b56249113b59"),
           ("141_part2",second,first,"f5b7e4ba033c280a914f19687632daebc3a283d9d297d589beddaa2b94cd5064",wh,"1d4e50b59897ccc23af0c41d823b4e6553de26e4c2a51ab1c684a51014f09800"),
           ("141_part3",last,second,"550a9a644d09a91bf521529b2059587f1f111bf22530e8c826d92addcbc9bbef",wh,"ac7af4768877d1f46a39e96a1190cf66b6cfb53d22a50a7cdba0c5ed20fc33bc")]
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
            assert digest(get('round141_worker.py'))==worker_hash==j.get('worker_sha256',wh) and j['all_ok']
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round134_worker','round135_worker','round136_worker','research_round126','round141_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import research_round141 as p, research_round141_part2 as q, inspect
        print(p.run_1_unified_codec_equivalence())
        print(p.run_3_preserve_unknown_legacy_origins()['ok'])
        print(q.run_5_three_update_chain_revalidation())
        child="""
import sys,os,json,time
from pathlib import Path
from round141_worker import unified_staged_worker_v141
args=json.loads(sys.argv[2])
from round141_worker import UnifiedStateStoreV140 as Store
begin=Store.begin_repair_tx
def wrapped(self,*a,**kw):
    if sys.argv[1]=='before_tx': os._exit(73)
    result=begin(self,*a,**kw)
    if sys.argv[1]=='after_tx': os._exit(73)
    return result
Store.begin_repair_tx=wrapped
def stop(stage):
    if stage==sys.argv[1]: os._exit(73)
if sys.argv[1]=='race':
    base=Path(args[0]).parent
    (base/args[6]).touch()
    until=time.monotonic()+20
    while not all((base/k).exists() for k in ('w1','w2')):
        if time.monotonic()>until: sys.exit(4)
        time.sleep(.002)
res=unified_staged_worker_v141(*args,hook=stop)
sys.exit(0 if res['decision']=='accept' else 2)
"""
        def launch(args,cut):
            return subprocess.Popen([sys.executable,'-B','-c',child,cut,json.dumps(args,default=lambda v:v.tolist())],cwd=root)
        def pair(a,b):
            writers=[launch(a,'race'),launch(b,'race')]
            return [p.wait(timeout=45) for p in writers]
        q._fork_exit_v141=lambda args,cut_stage,exit_code: launch(args,cut_stage).wait(timeout=45)
        q._fork_run_pair=pair
        code=inspect.getsource(q.run_4_two_writer_recovery)
        code=code[:code.index('    cuts =')]+"    cuts = ('before_tx','after_tx')\\n    reps = 10\\n".replace('\\n','\n')+code[code.index('    total ='):]
        code=code.replace('if ok:',"""E=np.diag([.3,.3,.3,0.])
                db=sqlite3.connect(a[2])
                recs=db.execute('select idempotency_key,version,payload_hash from publications order by version').fetchall()
                db.close()
                ok=ok and np.array_equal(mv.mem,E) and np.array_equal(st._Y,E.astype(np.float32)) and len(recs)==len(st._committed_keys)==5 and all(st._committed_keys[k]==(v,h) for k,v,h in recs)
                print(cut,r,ec,codes,ok,[rec[0] for rec in recs[-2:]],flush=True)
                if ok:""")
        exec(code,vars(q))
        print(q.run_4_two_writer_recovery())
