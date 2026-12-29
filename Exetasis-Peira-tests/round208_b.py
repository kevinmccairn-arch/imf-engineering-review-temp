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
    rev='057f5be48c603a83c3a057a8b36b2c856c0a715f'
    print(sys.platform,sys.version,np.__version__)
    with tempfile.TemporaryDirectory(dir=Path.cwd()) as td:
        root=Path(td)
        commits=git('rev-list','--reverse','1f183af..'+rev).decode().split()
        assert len(commits)==2
        for i,suffix in enumerate(['phaseA','phaseB','phaseC','part4']):
            n='208_'+suffix
            rev=commits[[0,0,0,1][i]]
            base='runs_v3/research_round'+n+'/'
            j=json.loads(get(base+'results.json'))
            assert j['commit']==git('rev-parse',rev+'^').decode().strip()
            name='research_round'+n+'.py'
            script=get(name)
            assert digest(script)==j['script_sha256']
            wh=digest(get('round208_worker.py'))
            assert wh==j['worker_sha256']=='bbb3fef8c5ef17ff991d8a6d3cc581edb671809cc02e2fd38250a4701c7010be'
            print('worker match',wh==j['worker_sha256'],wh,'declared',j['worker_sha256'])
            lines=get(base+'MANIFEST.sha256').decode().splitlines()
            for line in lines:
                h,file=line.split()
                assert digest(get(base+file))==h
            print(n,rev,len(lines),'manifest and script verified',digest(get(base+'results.json')))
            (root/name).write_bytes(script)
        for name in ['round208_worker','round207_worker','round206_worker','round205_worker','round204_worker','round203_worker','round202_worker','round201_worker','round200_worker','round199_worker','round198_worker','research_round197_part2','round197_worker','round196_worker','round195_worker','round194_worker','round193_worker','round192_worker','round191_worker','round190_worker','round189_worker','round185_worker','round184_worker','round183_worker','round182_worker','round181_worker','research_round181_part6','round186_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)




        import round206_worker as w
        assert sys.platform=='win32' and w.msvcrt and not w.fcntl
        print('Native Windows msvcrt, spawn, os._exit(73)')
        print('SYNTHETIC matrix for B parity only. One exit per boundary. Ignore timings and temporary harness hashes.')
        rng=np.random.default_rng(205)
        np.savez(root/'fixture.npz',D=rng.standard_normal((100000,384),dtype=np.float32),Q=rng.standard_normal((30,384),dtype=np.float32))
        print('Native Windows peak working set in KiB. Synthetic input for shape parity only.')
        script=root/'research_round208_phaseB.py'
        code=script.read_text(encoding='utf8')
        code=code.replace('import resource','''import ctypes
def peak_kb():
    class Counters(ctypes.Structure):
        _fields_=[('cb',ctypes.c_uint32),('faults',ctypes.c_uint32),('peak',ctypes.c_size_t),('rest',ctypes.c_size_t*7)]
    c=Counters()
    c.cb=ctypes.sizeof(c)
    assert ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(-1),ctypes.byref(c),c.cb)
    return c.peak//1024''').replace('resource.getrusage(resource.RUSAGE_SELF).ru_maxrss','peak_kb()')
        code=code.replace('np.load(str(REAL_NPZ))','np.load("fixture.npz")').replace('"commit": _git_head()', '"commit": "Windows adapted fixture"')
        script.write_text(code,encoding='utf8')
        subprocess.run([sys.executable,'-B',script.name],cwd=root,check=True)
        print((root/'runs_v3'/script.stem/'results.json').read_text())
