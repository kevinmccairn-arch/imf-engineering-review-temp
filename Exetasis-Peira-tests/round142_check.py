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
    parent="1253738d2a4652c628154f5265e20c08798db081"
    first="2fa98fb2de4c75135a42cbeadf77f649521775f4"
    second="198aa8ff11b9fb2469ce44e33f6a3c5286f06334"
    last="f90f14c3b97b8b00e0fcdeaaa1632424ca3bd6e5"
    wh="3f6aa040724194b7cfd973be70346366e43ffca9673b1fb81723abdaf4ae05de"
    items=[("142",first,parent,"add4197e017bf561adbdd08231fff86cda67b674ccadf27ed7c61ebf6490ab12",wh,"15ebd749ae141e3484c1a38558e48b938d3ab8e90cd8bcc483fb9b5baed4428d"),
           ("142_part2",second,first,"53a1cb699190fe6c349f14f4f5a9ea431858be65600f5087c355b7143cda9bca",wh,"bf0b2b3d15ad8e59d6373c08d675dc9e8f41e9e12244ebb1065bcf354ca6b1db"),
           ("142_part3",last,second,"c3a4aafb80e773c5249a2fff35666d8235698cde899f98bf9a43b84abf991b6c",wh,"a88c774bdaf5057f406b567d2c2a66cedb624ea99755be254e9057008cc4adf4")]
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
            assert digest(get('round142_worker.py'))==worker_hash==j.get('worker_sha256',wh) and j['all_ok']
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round134_worker','round135_worker','round136_worker','research_round126','round142_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import research_round142 as p, research_round142_part2 as q, inspect
        print(p.run_1_exclude_unresolved_retrieval())
        print(q.run_3_and_4())
        child="""
import sys,os,json
from round142_worker import unified_staged_worker_v142
def stop(stage):
    if stage=='after_mark_unresolved': os._exit(73)
unified_staged_worker_v142(*json.load(sys.stdin),hook=stop)
"""
        def crash(*args):
            return subprocess.run([sys.executable,'-B','-c',child],cwd=root,input=json.dumps(args,default=lambda v:v.tolist()),text=True,timeout=30).returncode
        p.crash=crash
        code=inspect.getsource(p.run_2_atomic_eligibility_real_exits)
        code=code[:code.index('            pid =')]+"""            ec=crash(*a,'S','other',1,1,0,x1,0.3*x1,X,Y_good,ids)
            before=retrieve_eligible_top_k(a[3],a[1],'S',q_both,k=4)
            assert ec==73 and all(hit['fact_id']!=0 for hit in before)
"""+code[code.index('            if ec == 73:'):]
        exec(code,vars(p))
        print(p.run_2_atomic_eligibility_real_exits())
