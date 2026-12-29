"""Run with NumPy and a Git checkout of Exetasis-Peira as the first argument."""
import contextlib, hashlib, io, json, subprocess, sys, tempfile
from pathlib import Path
import numpy as np

def git(*args):
    return subprocess.check_output(["git","-C",sys.argv[1],*args])

def get(path):
    return git("show",rev+":"+path)

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def recover_child(stg,ck,pub,bar,queue):
    from round216_worker import recover_and_reconcile_v216
    bar.wait(timeout=25)
    queue.put(recover_and_reconcile_v216(stg,ck,journal_p=pub,lock_timeout_s=5))
if __name__ == "__main__":
    rev='30d70ddc19fb096c5dc11d7a51f4752951516279'
    print(sys.platform,sys.version,np.__version__)
    with tempfile.TemporaryDirectory(dir=Path.cwd()) as td:
        root=Path(td)
        commits=git('rev-list','--reverse','199e8de..'+rev).decode().split()
        assert len(commits)==6
        for rev,n in zip(commits,['216_phaseA','216_part2_ordered_audit','216_part3_recovery','216_part4_500_crashes','216_part5_val64k','216_part6_econ_frontier']):
            base='runs_v3/research_round'+n+'/'
            j=json.loads(get(base+'results.json'))
            name='research_round'+n+'.py'
            name=name.replace('part3_recovery.', 'part3_recovery_matrix.').replace('part5_val64k','part5_validation_and_64k')
            script=get(name)
            wh=digest(get('round'+n[:3]+'_worker.py'))
            assert wh==j['worker_sha256']=='23cf91aba447c6301f3d07f394041df5288927dc7fc02036d8fd8b4abdcd5869'
            assert j['script_sha256']==digest(script)
            for line in get(base+'MANIFEST.sha256').decode().splitlines():
                h,file=line.split()
                assert digest(get(base+file))==h
            print(n,rev,'manifest/script/worker OK',digest(get(base+'results.json')), 'parent',j.get('commit')==git('rev-parse',rev+'^').decode().strip(), 'all_ok',j.get('all_ok'))
            (root/name).write_bytes(script)
        for name in ['round216_worker','round215_worker','round161_worker','round214_worker','round213_worker','round212_worker','round211_worker','round210_worker','round209_worker','round208_worker','round207_worker','round206_worker','round205_worker','round204_worker','round203_worker','round202_worker','round201_worker','round200_worker','round199_worker','round198_worker','research_round197_part2','round197_worker','round196_worker','round195_worker','round194_worker','round193_worker','round192_worker','round191_worker','round190_worker','round189_worker','round185_worker','round184_worker','round183_worker','round182_worker','round181_worker','research_round181_part6','round186_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,check=True)

        import research_round216_part5_validation_and_64k as bench
        from unittest.mock import patch
        writer=bench.unified_staged_worker_v214
        def track(*args,**kw):
            out=writer(*args,**kw)
            print('scheduled write',args[6],out.get('ok'),out.get('reason'),out.get('ckpt_version'),flush=True)
            return out
        with patch.object(bench,'unified_staged_worker_v214',track):
            print('real Windows workload',bench._item12_seven_transition_64k())
