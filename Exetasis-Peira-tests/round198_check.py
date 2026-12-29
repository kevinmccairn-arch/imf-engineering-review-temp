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
    first='2155782b10480f59c5b267fd55703d746e2bee9d'
    final='644416ecc1dd44ad38964896f70696ff78f92ae6'
    items=[('198',first,final)]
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

            wh=digest(get("round198_worker.py"))
            print("worker",wh,"script",digest(script))
            assert wh==j.get('worker_sha256',wh)
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round198_worker','research_round197_part2','round197_worker','round196_worker','round195_worker','round194_worker','round193_worker','round192_worker','round191_worker','round190_worker','round189_worker','round185_worker','round184_worker','round183_worker','round182_worker','round181_worker','research_round181_part6','round186_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)




        import research_round198 as r, research_round197_part2 as prev
        import threading, mmap
        from unittest.mock import patch
        assert digest(raw)=='a2763d276a9adf6580a1456c3a0fc96f841518c7f45de8ff30d59387c3985d6e'
        for n in ('193','195'):
            path=f'runs_v3/research_round{n}_part2/results.json'
            (root/path).parent.mkdir(parents=True)
            (root/path).write_bytes(get(path))
        print(r.test_1_windows_retry_recovery(root))
        print(r.test_3_transition_availability())
        print(r.test_4_overlapping_memmaps(root))
        print(r.test_5_doc_id_rank_instability())
        print(r.test_6_utility_breakeven())
        prev.OUT_DIR=root/'sidecar'
        prev._git_head=lambda:rev
        prev.AuthBoundCompactCacheV197Atomic=r.AuthBoundCompactCacheV198
        def write(*a):
            attempts.append(r.write_sidecar_atomic_v198(*a)['attempts'])
        prev.write_sidecar_atomic=write
        for trial in range(3):
            failures,attempts=[],[]
            threading.excepthook=lambda e:failures.append(str(e.exc_value))
            with contextlib.redirect_stdout(io.StringIO()):
                prev.main()
            result=json.loads((prev.OUT_DIR/'results.json').read_text())
            print('sidecar',trial,'writes',len(attempts),'retries',sum(attempts)-len(attempts),'errors',failures,result['stats'],'truncated refused',result['truncated_sidecar_fail_closed_ok'])
        cls=r.AuthBoundCompactCacheV198
        real=cls.query_dual_channel_authoritative
        for label in ('original','duplicate IDs and missing revisions','99 percent refused'):
            sub=root/label
            sub.mkdir()
            def control(*a,**kw):
                v=real(*a,**kw)
                if v[-1] is None:
                    if label.startswith('duplicate'):
                        return v[:2]+([int(v[2][0])]*10,)+v[3:6]+([],None)
                    if label.startswith('99'):
                        with lock:
                            if v[3] in seen:
                                return [],[],[],-1,-1,-1,[],'generation_mismatch'
                            seen.add(v[3])
                return v
            lock,seen=threading.Lock(),set()
            with patch.object(cls,'query_dual_channel_authoritative',control):
                print(label,r.test_2_multigen_concurrency(sub))
