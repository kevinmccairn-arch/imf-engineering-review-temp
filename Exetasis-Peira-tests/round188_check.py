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
    first='f342945d7f576e3a365a1ff1396966180bf6d3df'
    items=[('188_phase'+str(i),first,'13689016208afcd7127eb9d8f37d2177e8f2e422') for i in range(1,4)]
    items.append(('188_part4','ecafa9f7575cb7983dff0974dedf2fe01bd550f1',first))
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

            wh=digest(get("round186_worker.py"))
            print("worker",wh,"script",digest(script))
            assert wh==j.get('worker_sha256',wh)
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round185_worker','round184_worker','round183_worker','round182_worker','round181_worker','research_round181_part6','round186_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import research_round158 as p, round186_worker as w
        import research_round188_phase1 as r
        from round181_worker import AuthBoundCompactCacheV180
        from unittest.mock import patch
        r.OUT_DIR=root/'results'
        r._git_head=lambda:rev

        for n in (0,3,9,10):
            elig=np.arange(15)<n
            sc=np.where(elig,np.arange(15,dtype=float),-np.inf)
            got=w.select_protected_score_merged_v186(sc,elig,8,10)
            ref=w.oracle_protected_score_merged_v186(sc,elig,8,10)
            print('eligible',n,'ineligible returned',sum(not elig[i] for i in got),'fixture flags',got!=ref or any(not elig[i] and np.isfinite(sc[i]) for i in got))
        backing=bytearray(512)
        print('512 byte buffer via two frombuffer views',r._backing_buffer_bytes([np.frombuffer(backing,dtype=np.uint8) for _ in range(2)]))
        orig=w.AuthBoundCompactCacheV186.query_dual_channel_authoritative
        def corrupt(*args,**kwargs):
            a,d,c,g,ar,mv,rv,reason=orig(*args,**kwargs)
            if reason is None:
                c=c.copy()
                c[-1]=c[0]
                rv=[]
            return a,d,c,g,ar,mv,rv,reason
        import inspect
        fn=r.test_2_3_concurrent_64k_and_live_revoke
        source=inspect.getsource(fn).replace("8, 8000","8, 100")
        scope=vars(r).copy()
        exec(source,scope)
        with patch.object(w.AuthBoundCompactCacheV186,'query_dual_channel_authoritative',corrupt):
            print('injected duplicate last ID and missing revisions, shortened loop',scope[fn.__name__](root))
        print('original unmodified full run')
        print('exit',r.main())
