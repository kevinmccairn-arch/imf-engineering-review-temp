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
        import research_round203_phaseA as r, round203_worker as w
        import sqlite3
        code="""import os,sys,numpy as np
from round203_worker import unified_staged_worker_v202
boundary=sys.argv[1]
a=sys.argv[2:]
ids=np.repeat(np.arange(32),2)
X=np.eye(4)[ids%4]
def hit(name):
    if name==boundary: os._exit(73)
unified_staged_worker_v202(*a,'S','p1',3,1,0,X[0],.40*X[0],X,2*X,ids,hook=hit)
"""
        def dbread(path,sql):
            with contextlib.closing(sqlite3.connect(path)) as db:
                return db.execute(sql).fetchall()
        for bound in ['after_mem_replace','before_ckpt_replace','before_ckpt_meta','after_idx_save','after_journal']:
            a,ids,X,Y,*_=r._setup_store(root,bound,'store-X',origin=0.,n_facts=64)
            w.unified_staged_worker_v202(*a,'S','p0',2,1,0,X[0],.35*X[0],X,Y,ids)
            child=subprocess.run([sys.executable,'-B','-c',code,bound,*a],cwd=root,timeout=30)
            print(bound,'exit',child.returncode)
            assert child.returncode==73
            for trial in range(2):
                try:
                    w.unified_staged_worker_v202(*a,'S','p1',3,1,0,X[0],.40*X[0],X,Y,ids)
                    m=json.loads(Path(a[3]+'.meta.json').read_text())
                    db=dict(dbread(a[1],'select key,value from store_meta'))
                    h=digest(Path(a[3]).read_bytes())
                    versions=dbread(a[2],'select version from publications order by version')
                    print(trial,'versions',versions,'db',db['ckpt_version'],'meta',m['ckpt_version'],'digest',h==m['ckpt_sha256']==db['ckpt_sha256'],'reservations',dbread(a[0],'select count(*) from reservations'),'intents',dbread(a[1],'select count(*) from pending_ckpt_intents'))
                except Exception as e:
                    print(trial,type(e).__name__,str(e))

        # Pause the actual staged publisher immediately before metadata and launch a second OS writer.
        import time
        a,ids,X,Y,*_=r._setup_store(root,'overlap','store-X',origin=0.,n_facts=64)
        w.unified_staged_worker_v202(*a,'S','p0',2,1,0,X[0],.35*X[0],X,Y,ids)
        paused=code.replace('if name==boundary: os._exit(73)',"""if name==boundary:
        print('paused',flush=True)
        assert sys.stdin.readline().strip()=='continue'""")
        second=code.replace("'p1',3","'p2',4").replace('unified_staged_worker_v202(*a',"print('ready',flush=True)\nunified_staged_worker_v202(*a")
        def start(c):
            return subprocess.Popen([sys.executable,'-B','-u','-c',c,'before_ckpt_meta',*a],cwd=root,text=True,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
        with start(paused) as p1:
            assert p1.stdout.readline().strip()=='paused'
            with start(second.replace('if name==boundary: os._exit(73)','pass')) as p2:
                assert p2.stdout.readline().strip()=='ready'
                time.sleep(.3)
                print('second pending',p2.poll() is None)
                p1.communicate('continue\n',timeout=30)
                p2.communicate(timeout=30)
                print('writers',p1.returncode,p2.returncode)
        m=json.loads(Path(a[3]+'.meta.json').read_text())
        db=dict(dbread(a[1],'select key,value from store_meta'))
        print('journal',dbread(a[2],'select version from publications order by version'),'reservations',dbread(a[0],'select count(*) from reservations'),'db',db['ckpt_version'],'meta',m['ckpt_version'],'digest',digest(Path(a[3]).read_bytes())==m['ckpt_sha256']==db['ckpt_sha256'])

        import research_round203_phaseB as b
        print('synthetic interior',b.test_10_no_redundant_fp64())
