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
    rev='5357a1bd4ebeacfc33f216124dc741dd52f59ff5'
    print(sys.platform,sys.version,np.__version__)
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        commits=git('rev-list','--reverse','5306260..'+rev).decode().split()
        assert len(commits)==3
        for i in range(1,6):
            n='202_'+('phase'+chr(64+i) if i<4 else 'part'+str(i))
            rev=commits[max(0,i-3)]
            base='runs_v3/research_round'+n+'/'
            j=json.loads(get(base+'results.json'))
            assert j['commit']==git('rev-parse',rev+'^').decode().strip()
            name='research_round'+n+'.py'
            script=get(name)
            assert digest(script)==j['script_sha256']
            if 'worker_sha256' in j: assert digest(get('round202_worker.py'))==j['worker_sha256']
            lines=get(base+'MANIFEST.sha256').decode().splitlines()
            for line in lines:
                h,file=line.split()
                assert digest(get(base+file))==h
            print(n,rev,len(lines),'verified',digest(get(base+'results.json')))
            (root/name).write_bytes(script)
        for name in ['round202_worker','round201_worker','round200_worker','round199_worker','round198_worker','research_round197_part2','round197_worker','round196_worker','round195_worker','round194_worker','round193_worker','round192_worker','round191_worker','round190_worker','round189_worker','round185_worker','round184_worker','round183_worker','round182_worker','round181_worker','research_round181_part6','round186_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)




        import research_round202_phaseA as r,round201_worker as w
        from unittest.mock import patch
        print('Windows lock',w.msvcrt is not None)
        with patch.object(r.mp,'get_context',return_value=r.mp.get_context('spawn')):
            print(r.test_1_2_unified_lock_blocking(root))
        print(r.test_3_4_5_6_eng(root))
        print('64k',r.test_7_dynamic_64k(root))
