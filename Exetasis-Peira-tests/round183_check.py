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
    chain="3fe3522821b363e75445f81460bd3ca33d55881e 2827f13ed01c0b82220f290dde18fb311a33e8d8 111ff0bae0720b3e349a1fc67b35d7ae589d5c69 40132f680b3a6f299d2ae092ea2b4a7d8a8b1588 2f198c76c94a94c4f74ac18353d2592dc2f2c769 33b2d6b710a02112c6c74bd19f0e52c7a38aeecc".split()
    items=[("183_"+name,chain[i],chain[i-1]) for name,i in zip("phase1 phase2 phase3 part4 ext ext2 ext3 ext4".split(),[1,1,1,2,3,3,4,5])]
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

            wh=digest(get("round183_worker.py"))
            print("worker",wh,"script",digest(script))
            assert wh==j.get('worker_sha256',wh)
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round182_worker','round181_worker','research_round181_part6','round183_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import research_round158 as p, round183_worker as w






        import research_round183_phase1 as r
        for fn in [r.test_2_genuine_byte_accounting,r.test_3_committed_y_score_merge,r.test_4_refused_revs_validator,r.test_5_forced_barrier_schedules]:
            result=fn() if fn==r.test_4_refused_revs_validator else fn(root)
            print(fn.__name__,result)
            assert result['ok']
        from unittest.mock import patch
        from round181_worker import AuthBoundCompactCacheV180
        def refuse(*args,**kwargs):
            e=np.empty(0,dtype=np.int64)
            return e,e,e,-1,-1,-1,[],'unexpected'
        sub=root/'negative'
        sub.mkdir()
        with patch.object(w.AuthBoundCompactCacheV183,'query_dual_channel_authoritative',refuse):
            print('forced all refused',r.test_5_forced_barrier_schedules(sub,n_schedules=2))
        a,ids,X,Y,*_=p._setup_store(root,'race','demo',origin=0.,n_facts=16)
        z=np.eye(4)[0]
        def write(key,fid,value):
            w.unified_staged_worker_v183(*a,'S',key,fid,1,0,z,value*z,X,Y,ids)
        write('first',2,.35)
        ar=w.update_eligibility_atomic_v166(a[1],'S',0,1,'eligible','init')
        w.publish_membership_snapshot_v179(a[1],'demo','S',1,set(range(10)),set(range(10,16)))
        cache=w.AuthBoundCompactCacheV183(max_entries=2,max_bytes=1)
        def read(gen):
            return cache.query_dual_channel_authoritative(a[3],a[1],a[2],'S',z.astype(np.float32),1,7,3,min_auth_rev=ar,expected_store_id='demo',expected_membership_ver=1,expected_gen=gen,score_merged=True)
        before=read(1)
        print('reported',cache.total_cached_bytes(),'actual retained primary arrays',[(x.X_comp.nbytes,x.elig_ids.nbytes) for x in cache._entries.values()])
        cache=w.AuthBoundCompactCacheV183(max_entries=2)
        orig=AuthBoundCompactCacheV180.query_dual_channel_authoritative
        def interleave(*args,**kwargs):
            result=orig(*args,**kwargs)
            write('second',10,.95)
            return result
        with patch.object(AuthBoundCompactCacheV180,'query_dual_channel_authoritative',interleave):
            raced=read(1)
        after=read(2)
        for name,v in zip(['before','interleaved','after'],[before,raced,after]):
            print(name,'generation',v[3],'ranking',v[2].tolist(),'revs',v[6],'reason',v[7])
        assert before[2][:3].tolist()==[2,0,1] and raced[2].size==0 and after[2][0]==10
        stale=cache.query_dual_channel_authoritative(a[3],a[1],a[2],'S',z.astype(np.float32),1,7,3,min_auth_rev=ar,expected_store_id='demo',expected_membership_ver=2,expected_gen=2,score_merged=True)
        def record(v,reason):
            d=dict(got_store_id='demo',exp_store_id='demo',expected_refusal=reason is not None,reason=v[7],exp_reason=reason)
            for field,x in zip(('act','dor','comb','gen','ar','mv','revs'),v[:7]):
                x=x.tolist() if isinstance(x,np.ndarray) else x
                d['got_'+field]=x
                d['exp_'+field]=x
            return d
        rows=[record(after,None),record(stale,'membership_ver_mismatch')]
        print('live stale tuple',stale[3:],'paired validator',w.evaluate_migration_metrics_v183(rows))
        for mv in range(2,32):
            w.publish_membership_snapshot_v179(a[1],'demo','S',mv,set(range(10)),set(range(10,16)))
            assert cache.query_dual_channel_authoritative(a[3],a[1],a[2],'S',z.astype(np.float32),mv,7,3,min_auth_rev=ar,expected_store_id='demo',expected_membership_ver=mv,expected_gen=2)[-1] is None
        print('retained slices',len(cache._channel_slice_cache),'store mapping',len(cache.store_id_by_key))
