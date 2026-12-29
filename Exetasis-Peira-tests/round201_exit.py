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
    rev='530626077c34ae4a24d8688c6eec8d23031202d5'
    print(sys.platform,sys.version,np.__version__)
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        commits=git('rev-list','--reverse','39c44fd..'+rev).decode().split()
        assert len(commits)==5
        for i in range(1,8):
            n='201_'+('phase' if i<4 else 'part')+str(i)
            rev=commits[max(0,i-3)]
            base='runs_v3/research_round'+n+'/'
            j=json.loads(get(base+'results.json'))
            assert j['commit']==git('rev-parse',rev+'^').decode().strip()
            name='research_round'+n+'.py'
            script=get(name)
            assert digest(script)==j['script_sha256']
            if 'worker_sha256' in j: assert digest(get('round201_worker.py'))==j['worker_sha256']
            lines=get(base+'MANIFEST.sha256').decode().splitlines()
            for line in lines:
                h,file=line.split()
                assert digest(get(base+file))==h
            print(n,rev,len(lines),'verified',digest(get(base+'results.json')))
            (root/name).write_bytes(script)
        for name in ['round201_worker','round200_worker','round199_worker','round198_worker','research_round197_part2','round197_worker','round196_worker','round195_worker','round194_worker','round193_worker','round192_worker','round191_worker','round190_worker','round189_worker','round185_worker','round184_worker','round183_worker','round182_worker','round181_worker','research_round181_part6','round186_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        import round201_worker as w
        assert w.msvcrt and not w.fcntl
        code="""import os,sys
import round201_worker as w
ck,mode=sys.argv[1:]
def replace(src,dst):
    if mode=='before': os._exit(73)
    os.replace(src,dst)
    if mode=='after': os._exit(74)
w.write_sidecar_xproc_v201(ck,dict(ckpt_version=2),replace_fn=replace)
"""
        for mode in ('before','after'):
            ck=root/mode
            meta=Path(str(ck)+'.meta.json')
            w.write_sidecar_xproc_v201(ck,dict(ckpt_version=1))
            count=lambda:len(list(root.glob('.meta_tmp_*')))
            n=count()
            result=subprocess.run([sys.executable,'-B','-c',code,str(ck),mode],cwd=root,timeout=20)
            print(mode,'exit',result.returncode,'disk',json.loads(meta.read_text()))
            for trial in range(2): print('retry',w.write_sidecar_xproc_v201(ck,dict(ckpt_version=2)))
            print('new orphan temp files',count()-n)
