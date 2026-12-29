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
    rev='2cc95a87584c4bcf265888ec21dbd6aa6cfe3878'
    print(sys.platform,sys.version,np.__version__)
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        commits=git('rev-list','--reverse','5357a1b..'+rev).decode().split()
        assert len(commits)==2
        for i in range(1,5):
            n='203_'+('phase'+chr(64+i) if i<4 else 'part'+str(i))
            rev=commits[max(0,i-3)]
            base='runs_v3/research_round'+n+'/'
            j=json.loads(get(base+'results.json'))
            assert j['commit']==git('rev-parse',rev+'^').decode().strip()
            name='research_round'+n+'.py'
            script=get(name)
            assert digest(script)==j['script_sha256']
            wh=digest(get('round203_worker.py'))
            print('worker match',wh==j['worker_sha256'],wh,'declared',j['worker_sha256'])
            lines=get(base+'MANIFEST.sha256').decode().splitlines()
            for line in lines:
                h,file=line.split()
                assert digest(get(base+file))==h
            print(n,rev,len(lines),'manifest and script verified',digest(get(base+'results.json')))
            (root/name).write_bytes(script)
        for name in ['round203_worker','round202_worker','round201_worker','round200_worker','round199_worker','round198_worker','research_round197_part2','round197_worker','round196_worker','round195_worker','round194_worker','round193_worker','round192_worker','round191_worker','round190_worker','round189_worker','round185_worker','round184_worker','round183_worker','round182_worker','round181_worker','research_round181_part6','round186_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)




        import research_round203_phaseA as r,round201_worker as w
        from unittest.mock import patch
        print('Windows lock',w.msvcrt is not None)
        with patch.object(r.mp,'get_context',return_value=r.mp.get_context('spawn')):
            print(r.test_5_and_7_init_and_lock_timeout(root))

        print('64k',r.test_1_to_4_independent_ar_64k(root))
