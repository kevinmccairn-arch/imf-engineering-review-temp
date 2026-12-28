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
    parent="bf07128de4c917b2b269dcb1436148efa0cca0ff"
    wh="3731d0c5bbf48634e4579217590e364f4d70d85f4015cf8fae6e7253aeba4dc2"
    items=[]
    for n,last,sh,rh in [
        ("157","407d92671288426ce8bd36e2dcc6b7e4949bcd28","361556421d4a9fd5e1b008c1708635095d65d2ff58788dea37016ba45c4cee23","7119d5becc740c51649474ef3f44a58ab094f9f7cdcf89ef4eedf81ea5099a8a"),
        ("157_part2","127c68ef92784c135fd8c08826dcb8c868bdbad0","35be2332808d73d0d998f068554649957140c201298fa574582f007a236e5b9f","b398c8dbe4cd67a6ef4d2aaf1778a7977bc525318fb0ab6f958b4188878a8ae6"),
        ("157_part3","7b930dfc931f4445770eb171e07f9049d206e747","e8129e18651ac2b41e4f573a51978e6a792993b87e4335a863480777d0f31cc6","22b076cb745ec40669ef618c3ca48503572989bb57510aa3e247b37edefbbd00")]:
        items.append((n,last,parent,sh,wh,rh))
        parent=last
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
            assert digest(get('round157_worker.py'))==worker_hash==j.get('worker_sha256',wh) and j['all_ok']
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round157_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import research_round157 as p, round157_worker as w
        import sqlite3, threading, concurrent.futures

        proof=digest(b"audit_proof_0.125")
        def setup(name):
            global a,x,ids,X,Y
            a,ids,X,Y,x,y,_=p._setup_store(root,name,name)
            p._seed_legacy_corrupt(a,ids,X,Y,x,y)
        def repair(v=.125,key=proof,hook=None):
            return w.reconstruct_origin_verified_v157(*a[1:],"S",0,v*x,key,hook=hook)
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
import sys,json,numpy as np,round157_worker as w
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
            w.reconstruct_origin_verified_v157(*a[1:],"S",0,.125*x,proof)
            result='ok'
        elif role=='writer':
            result=w.unified_staged_worker_v157(*a,'S','new',2,1,0,z,.3*z,X,2*X,ids)['decision']
        else:
            result=str(w.retrieve_eligible_top_k(a[3],a[1],'S',x,k=1)[0])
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
