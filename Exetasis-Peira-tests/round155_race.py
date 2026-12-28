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
    parent="fe88b394925f6a6383bbc04633f3720c3db9d7f4"
    first="963841cf049a59b4b208ab028b67be9acb172b0f"
    last="e158f64f01e9f9af4c15c8b72a792746cf7326ae"
    wh="582740a1e1f239d204738310bbd494640f50ebd9ffd6ae2aa987d2aafd1253f0"
    items=[("155",first,parent,"b599e3b5ee2f43bb9ea602a92a01de12fec38a683e002ff0eb23747afd23620c",wh,"a1b55ab17906cb49a8fdbb74c8a0b68c41e953fec5a427cfcb18b6a2b37b43e3"),
           ("155_part2",last,first,"662bb98d28ebe446634a8f88df6b2e8e6848491b5c0f2ef705b29a7b3a4beae0",wh,"3d59e93f417665956b9390372b131a1f2c19dff64810469077f9e5b8a856a775")]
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
            assert digest(raw)==expected
            for line in get(base+"MANIFEST.sha256").decode().splitlines():
                h,file=line.split()
                assert digest(get(base+file))==h
            assert digest(script)==j["script_sha256"]
            print(n,"verified parent, manifest, script and result")
            assert digest(script)==script_hash
            parent=rev
            assert digest(get('round155_worker.py'))==worker_hash==j.get('worker_sha256',wh) and j['all_ok']
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round134_worker','round135_worker','round136_worker','research_round126','round155_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import research_round155 as p, round155_worker as w
        import sqlite3, threading, concurrent.futures

        proof=digest(b"audit_proof_0.125")
        def setup(name):
            global a,x,ids,X,Y
            a,ids,X,Y,x,y,_=p._setup_store(root,name,name)
            p._seed_legacy_corrupt(a,ids,X,Y,x,y)
        def repair(v=.125,key=proof,hook=None):
            return w.reconstruct_origin_verified_v155(*a[1:],"S",0,v*x,key,hook=hook)
        def read(db=None):
            return w.retrieve_eligible_top_k(a[3],db or a[1],"S",np.array([1.,1.,0.,0.]))[0]
        def state():
            m=w.VersionedProvisionalMemoryV2.load_state(json.loads(Path(a[4]).read_text()))
            st=w.ImmutableIndexStoreV2.load_checkpoint(a[3])
            return float(m.mem[0][0]),float(st._Y[0,0]),st._version
        def conflict():
            try: repair(.875,digest(b'competing'))
            except ValueError: pass
            else: raise AssertionError('competing proof accepted')
            try: repair(.875)
            except ValueError: return
            raise AssertionError("conflict accepted")
        from collections import Counter
        role_code="""
import sys,json,numpy as np,round155_worker as w
role=sys.argv[1]
for line in sys.stdin:
    a,proof=json.loads(line)
    x,_,z,_=np.eye(4)
    ids=np.repeat(np.arange(32),2)
    X=np.eye(4)[ids%4]
    print('ready',flush=True)
    assert input()=='go'
    try:
        if role=='repair':
            w.reconstruct_origin_verified_v155(*a[1:],"S",0,.125*x,proof)
            result='ok'
        elif role=='writer':
            result=w.unified_staged_worker_v155(*a,'S','new',2,1,0,z,.3*z,X,2*X,ids)['decision']
        else:
            result=str(w.retrieve_eligible_top_k(a[3],a[1],'S',x,k=1)[0]['score'])
    except Exception as e: result=type(e).__name__+' '+str(e)[:40]
    print(result,flush=True)
"""
        class Stop(Exception): pass
        with contextlib.ExitStack() as stack:
            procs=[stack.enter_context(subprocess.Popen([sys.executable,'-B','-c',role_code,r],cwd=td,stdin=-1,stdout=-1,text=True)) for r in ('repair','writer','reader')]
            rng=np.random.default_rng(154601)
            try:
                for cut in ['after_recon_mem','after_recon_idx','after_recon_journal']:
                    results=Counter()
                    for i in range(30):
                        setup(cut+str(i))
                        def interrupt(stage):
                            if cut==stage: raise Stop
                        try: repair(hook=interrupt)
                        except Stop: pass
                        else: raise AssertionError(cut)
                        for proc in procs: print(json.dumps([a,proof]),file=proc.stdin,flush=True)
                        for proc in procs: assert proc.stdout.readline().strip()=='ready'
                        for k in rng.permutation(3): print('go',file=procs[k].stdin,flush=True)
                        responses=tuple(proc.stdout.readline().strip() for proc in procs)
                        with contextlib.closing(sqlite3.connect(a[2])) as db:
                            rows=db.execute("select version,record_json from publications order by rowid").fetchall()
                            assert all(v==json.loads(j)['ver'] for v,j in rows)
                        results[responses,tuple(v for v,j in rows),state()]+=1
                    print(cut,results)
            finally:
                for proc in procs: proc.stdin.close()
