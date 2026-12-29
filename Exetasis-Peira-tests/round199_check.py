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
    first='9be586442c88c54dfbddc1a4d57f18ed92c14902'
    final='2155782b10480f59c5b267fd55703d746e2bee9d'
    items=[('199',first,final)]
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

            wh=digest(get("round199_worker.py"))
            print("worker",wh,"script",digest(script))
            assert wh==j.get('worker_sha256',wh)
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round199_worker','round198_worker','research_round197_part2','round197_worker','round196_worker','round195_worker','round194_worker','round193_worker','round192_worker','round191_worker','round190_worker','round189_worker','round185_worker','round184_worker','round183_worker','round182_worker','round181_worker','research_round181_part6','round186_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)




        import research_round199 as r, round199_worker as w
        from unittest.mock import patch
        import threading
        assert digest(raw)=='7991ef88ab840f761d1164ae8bb02349f76f987963a691f4901c1f532e1031f1'
        for n in ('193','195'):
            path=f'runs_v3/research_round{n}_part2/results.json'
            (root/path).parent.mkdir(parents=True)
            (root/path).write_bytes(get(path))
        print(r.test_4_separated_accounting(root))
        print(r.test_6_frozen_utility_policy())
        cls=r.AuthBoundCompactCacheV199
        real=cls.query_dual_channel_authoritative
        for label in ('original','duplicate','three','one_success_gen2','no_injection'):
            sub=root/label
            sub.mkdir()
            def control(*a,**kw):
                v=real(*a,**kw)
                if v[-1] is None:
                    if label=='duplicate':
                        return v[:2]+(np.repeat(v[2][0],10),)+v[3:6]+([],None)
                    if label=='three' or (label=='one_success_gen2' and kw['expected_gen']==2):
                        with lock:
                            if v[3] in seen:
                                return [],[],[],-1,-1,-1,[],'generation_mismatch'
                            seen.add(v[3])
                return v
            def publish(*a,**kw):
                if label=='no_injection': kw.pop('replace_fn')
                res=w.publish_gen_with_retry_v199(*a,**kw)
                attempts.append(res['sidecar_retry']['attempts'])
                return res
            lock,seen,attempts=threading.Lock(),set(),[]
            with patch.object(cls,'query_dual_channel_authoritative',control),patch.object(r,'publish_gen_with_retry_v199',publish):
                print(label,r.test_1_2_3_multigen_oracle_and_avail(sub),'attempts',attempts)
