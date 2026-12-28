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
    wh="5015ac97d5217242763524ebf9416bcaef31e48e72ba627da44e99b191a9f122"
    chain=["fafa2320acf26c60fd81a781a17c9991b8c0650c","e67f92b360f9c0323f8346d6e06d13a9cbb80a97","e4c01e6088358cd2bcf498372cd4237c5dc01b6f"]
    items=[(name,chain[i],chain[i-1]) for name,i in zip(["178","178_part2","178_part3","178_part4"],[1,1,2,2])]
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

            parent=rev
            assert digest(get('round178_worker.py'))==wh==j.get('worker_sha256',wh) and j['all_ok']
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round178_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import research_round158 as p, round178_worker as w

        import research_round178 as r
        for fn in (r.test_item1_paused_reader_migration,r.test_item2_migration_failure_detection):
            d=root/fn.__name__
            d.mkdir()
            result=fn(d)
            print(fn.__name__,result)
            assert result['ok']
        a,ids,X,Y,*_=p._setup_store(root,'move','demo',origin=0.,n_facts=16)
        z=np.eye(4)[0]
        w.unified_staged_worker_v178(*a,'S','m0',0,1,0,z,.4*z,X,Y,ids)
        ar=w.update_eligibility_atomic_v166(a[1],'S',0,1,'eligible','init')
        cache=w.AuthBoundCompactCacheV178(max_entries=8)
        old=set(range(10))
        def read(pool,mv,expected):
            aa,dd,cc,g,rev,v,rs,why=cache.query_dual_channel_versioned(a[3],a[1],a[2],'S',z.astype(np.float32),pool,set(range(16))-pool,mv,7,3,min_auth_rev=ar,expected_store_id='demo',expected_membership_ver=expected,expected_gen=1)
            print('generation',g,'authority',rev,'membership',v,'active',aa.tolist(),'dormant',dd.tolist(),'reason',why)
            return {'got_gen':g,'exp_gen':1,'got_mv':v,'exp_mv':2,'reason':why,'ids':cc.tolist()}
        stale=read(old,1,2)
        good=read(old-{2},2,2)
        wrong=read(old,2,2)
        print('same versions conflicting pools',r._validate_migration_records([good,wrong]))
        print('one served 1599 refused',r._validate_migration_records([good]+[stale]*1599))
        print('fractional expected version')
        read(old,2,2.5)
