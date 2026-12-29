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
    rev='32852bc531fff8c14ffde94009cd8916628d6c78'
    print(sys.platform,sys.version,np.__version__)
    with tempfile.TemporaryDirectory(dir=Path.cwd()) as td:
        root=Path(td)
        commits=git('rev-list','--reverse','2cc95a8..'+rev).decode().split()
        assert len(commits)==3
        for i,suffix in enumerate(['phaseA','phaseB','phaseC','part4','lock_stress','paired_quora']):
            n='204_'+suffix
            rev=commits[[0,0,0,1,2,2][i]]
            base='runs_v3/research_round'+n+'/'
            j=json.loads(get(base+'results.json'))
            assert j['commit']==git('rev-parse',rev+'^').decode().strip()
            name='research_round'+n+'.py'
            script=get(name)
            assert digest(script)==j['script_sha256']
            wh=digest(get('round204_worker.py'))
            print('worker match',wh==j['worker_sha256'],wh,'declared',j['worker_sha256'])
            lines=get(base+'MANIFEST.sha256').decode().splitlines()
            for line in lines:
                h,file=line.split()
                assert digest(get(base+file))==h
            print(n,rev,len(lines),'manifest and script verified',digest(get(base+'results.json')))
            (root/name).write_bytes(script)
        for name in ['round204_worker','round203_worker','round202_worker','round201_worker','round200_worker','round199_worker','round198_worker','research_round197_part2','round197_worker','round196_worker','round195_worker','round194_worker','round193_worker','round192_worker','round191_worker','round190_worker','round189_worker','round185_worker','round184_worker','round183_worker','round182_worker','round181_worker','research_round181_part6','round186_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        import research_round204_phaseA as r, research_round204_part4 as p
        import research_round204_phaseB as b, research_round204_lock_stress as m
        import round204_worker as w, threading, time, sqlite3
        from unittest.mock import patch
        print('normal accounting',p._item4_accounting())
        print('empty',p._validate_accounting([],[]))
        for label,req,status,floor in [('stable',True,'served',.90),('typo',1,'refused',.90),('transition',1,'refused',float('nan'))]:
            print(label,repr(req),status,floor,p._validate_accounting([dict(req_id=1,phase=label)],[dict(req_id=req,status=status)],floor))
        print(b.test_10_strict_elig_and_gids())
        print(p._item11_fallback_behaviour())
        db=root/'data#204.sqlite'
        with contextlib.closing(sqlite3.connect(db)) as con:
            con.execute('create table store_meta(key text, value text)')
            con.execute("insert into store_meta values('store_id','example')")
            con.commit()
        for url in ['file:'+str(db)+'?mode=ro',db.as_uri()+'?mode=ro']:
            try:
                with contextlib.closing(sqlite3.connect(url,uri=True)) as con:
                    print('URI',con.execute('select value from store_meta').fetchone())
            except sqlite3.Error as err:
                print('URI',repr(err))
        # Substitute the inner returned tuple only. Outer request and DB lookup remain unchanged.
        cache=w.AuthBoundCompactCacheV204
        orig=cache.query_dual_channel_authoritative
        saved=[]
        def substitute(self,*a,**kw):
            if kw['expected_store_id']=='store-B':
                result=orig(self,*a,**kw)
                if not saved: saved.append(result)
                return result
            return saved[0]
        with patch.object(cache,'query_dual_channel_authoritative',substitute), patch.object(r,'range',lambda *a: range(10) if a==(16000,) else range(*a),create=True):
            print('inner substitution, shortened 20 A + 20 B, inspect served/errors',r.test_2_3_5_two_store_provenance_64k(root))
        ctx=m.mp.get_context('spawn')
        def collect(target,args):
            q=ctx.Queue()
            ps=[ctx.Process(target=target,args=(*a,q)) for a in args]
            for proc in ps: proc.start()
            rows=[q.get(timeout=30) for proc in ps]
            for proc in ps:
                proc.join(10)
                assert proc.exitcode==0
            return rows
        lock=root/'storm.lock'
        with w.cross_process_lock_deadline_v204(lock):
            rows=collect(m._deadline_contender,[(str(lock),.05)]*12)
        print('Windows 12 contenders held through completion',rows)
        ck=root/'test.npz'
        ck.write_bytes(b'stub')
        assert w.write_sidecar_v204(ck,dict(ckpt_version=1,ckpt_sha256='v1_sha'),allow_create=True)['ok']
        writers=collect(m._writer_worker,[(str(ck),i,25) for i in range(8)])
        print('8x25',writers,Path(str(ck)+'.meta.json').read_text())
        box=w._get_path_lock_v202(ck)
        ready=threading.Event()
        def hold():
            with box.lock:
                ready.set()
                time.sleep(.30)
        thread=threading.Thread(target=hold)
        thread.start()
        ready.wait()
        start=time.perf_counter()
        result=w.write_sidecar_v204(ck,dict(ckpt_version=27,ckpt_sha256='v27_sha'),lock_timeout_s=.05)
        print('50ms local contention',round(1000*(time.perf_counter()-start),2),result)
        thread.join()
