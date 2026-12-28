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
    parent="e158f64f01e9f9af4c15c8b72a792746cf7326ae"
    wh="439d9c58e7b77cc797b9cb928220699e1f3f0a6fc5f851f944cdd826396fe3fd"
    items=[]
    for n,last,sh,rh in [
        ("156","21b0430c1e26c743bf4ab4e285a305dd9c41e9ad","ed889ed3578d1578c5f488d402e0d8209275dee66a7d3dcd0e7a5971c01871d6","38c4e38045917a07707f134bedce50783a2781c006d0044c517ac50f704cc9ed"),
        ("156_part2","6f5e77feba4ea5c2d5890d538790ebf257d3ed30","643f835f4e80b92558588cbfe78b765d5ed20a933c93e7c40e6fb261df7f7d76","cb3b3eb799dd8e968b403ff0ff0e7899b2c339ad2c8ab0c3531d03d8a7888da4"),
        ("156_part3","ecdf877af2d9ce983155ed50f9da6472b22f7589","5144ef7f38cf6ec9a99445adb61aef3186036c0ce3b3a3f81e3289e6b95c9bb2","817a091fb2e6b9c265069b4b80c2532931e61df149ebe8a83c993ca1517ac220"),
        ("156_part4","327579bd6ebf22bbba6a1610e87b892108605c07","6efe5aab19af876094a9f62c5ec2eef681d54f191203f0f37c0e84a3894d22af","82a1fa0e1164ebd57a7c83f1c2edbcf55ea57fbbe1a018c44aa6855a451a1993"),
        ("156_part5","bf07128de4c917b2b269dcb1436148efa0cca0ff","e7137514f70eff7fb24bcc76a837e9806c5b720de8c2b29da8d6aa664cd900cc","a8542422ecd25754fd44efdf3f887dff025aba85e2c05b8053d698bdc96d0679")]:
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
            assert digest(get('round156_worker.py'))==worker_hash==j.get('worker_sha256',wh) and j['all_ok']
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round156_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import research_round156 as p, round156_worker as w
        import sqlite3, threading, concurrent.futures

        proof=digest(b"audit_proof_0.125")
        def setup(name):
            global a,x,ids,X,Y
            a,ids,X,Y,x,y,_=p._setup_store(root,name,name)
            p._seed_legacy_corrupt(a,ids,X,Y,x,y)
        def repair(v=.125,key=proof,hook=None):
            return w.reconstruct_origin_verified_v156(*a[1:],"S",0,v*x,key,hook=hook)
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
import sys,json,numpy as np,round156_worker as w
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
            w.reconstruct_origin_verified_v156(*a[1:],"S",0,.125*x,proof)
            result='ok'
        elif role=='writer':
            result=w.unified_staged_worker_v156(*a,'S','new',2,1,0,z,.3*z,X,2*X,ids)['decision']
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
