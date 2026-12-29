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
    rev='d8629f095c0d67b98fbfc404ec8f9d3d34ec38d7'
    print(sys.platform,sys.version,np.__version__)
    with tempfile.TemporaryDirectory(dir=Path.cwd()) as td:
        root=Path(td)
        commits=git('rev-list','--reverse','5aedf27..'+rev).decode().split()
        assert len(commits)==3
        for i,suffix in enumerate(['phaseA','phaseB','phaseC','part4']):
            n='206_'+suffix
            rev=commits[[0,1,1,2][i]]
            base='runs_v3/research_round'+n+'/'
            j=json.loads(get(base+'results.json'))
            assert j['commit']==git('rev-parse',rev+'^').decode().strip()
            name='research_round'+n+'.py'
            script=get(name)
            assert digest(script)==j['script_sha256']
            wh=digest(get('round206_worker.py'))
            assert wh==j['worker_sha256']=='29bc31ba34956eec6a5ece2c3713bd47a12bb5fb3eb3ee240a723a056d0b4672'
            print('worker match',wh==j['worker_sha256'],wh,'declared',j['worker_sha256'])
            lines=get(base+'MANIFEST.sha256').decode().splitlines()
            for line in lines:
                h,file=line.split()
                assert digest(get(base+file))==h
            print(n,rev,len(lines),'manifest and script verified',digest(get(base+'results.json')))
            (root/name).write_bytes(script)
        for name in ['round206_worker','round205_worker','round204_worker','round203_worker','round202_worker','round201_worker','round200_worker','round199_worker','round198_worker','research_round197_part2','round197_worker','round196_worker','round195_worker','round194_worker','round193_worker','round192_worker','round191_worker','round190_worker','round189_worker','round185_worker','round184_worker','round183_worker','round182_worker','round181_worker','research_round181_part6','round186_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)




        import round206_worker as w
        assert sys.platform=='win32' and w.msvcrt and not w.fcntl
        print('Native Windows msvcrt, spawn, os._exit(73), hold until contenders finish')
        print('SYNTHETIC matrix for B/C parity only. Ignore timings and temporary harness hashes.')
        rng=np.random.default_rng(205)
        np.savez(root/'fixture.npz',D=rng.standard_normal((100000,384),dtype=np.float32),Q=rng.standard_normal((30,384),dtype=np.float32))
        for phase in ['phaseA','phaseB','phaseC','part4']:
            script=root/f'research_round206_{phase}.py'
            src=script.read_text(encoding='utf8').replace('get_context("fork")','get_context("spawn")')
            src=src.replace('os.kill(os.getpid(), signal.SIGKILL)','os._exit(73)').replace('== -signal.SIGKILL','== 73')
            src=src.replace('time.sleep(0.20)','for proc in procs: proc.join(10)')
            src=src.replace('np.load(str(REAL_NPZ))','np.load("fixture.npz")').replace('"commit": _git_head()', '"commit": "Windows adapted fixture"')
            script.write_text(src,encoding='utf8')
            result=subprocess.run([sys.executable,'-B',script.name],cwd=root,timeout=120)
            raw=json.loads((root/'runs_v3'/script.stem/'results.json').read_text())
            print({k:v for k,v in raw.items() if isinstance(v,dict)})
            assert result.returncode==0 and raw['all_ok']
