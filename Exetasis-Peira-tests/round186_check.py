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
    gate='76d921e311303ce25ac67b7323fd657ff9434212'
    items=[("185_arguana_gate",gate,'57b54c835f40a452ee3cad687f2b657edc90fb9b')]+[("186_phase"+str(i),"e846b7399d650ca219dc85acceb10f680cff745c",gate) for i in range(1,4)]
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

            wh=digest(get("round"+n[:3]+"_worker.py"))
            print("worker",wh,"script",digest(script))
            assert wh==j.get('worker_sha256',wh)
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round185_worker','round184_worker','round183_worker','round182_worker','round181_worker','research_round181_part6','round186_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import research_round158 as p, round186_worker as w
        import research_round186_phase1 as r
        from round181_worker import AuthBoundCompactCacheV180
        from unittest.mock import patch
        r.OUT_DIR=root/'results'
        r._git_head=lambda:rev
        assert r.main()==0

        for counts in [(200,198,0,2,0),(200,201,-1,0,0),(200,199.5,.5,0,0),(200,1,199,0,0)]:
            print('aggregate',counts,w.evaluate_concurrent_v186(*counts)['passed'])

        print('sensitivity',r.test_3_selector_and_sensitivity())
        buf=np.zeros(1024,dtype=np.uint8)
        print('one backing buffer',buf.nbytes,'two views counted',w._deep_ndarray_bytes([buf[:],buf[:]],set()))
        print('short view counted',w._deep_ndarray_bytes(buf[:1],set()))
        for seed in range(100):
            sc=np.random.default_rng(seed).integers(0,2,50).astype(float)
            am=np.arange(50)%2==0
            act=np.flatnonzero(am)
            cand=np.unique(np.r_[np.argpartition(-sc,15)[:15],act[np.argpartition(-sc[act],10)[:10]]])
            full=w.select_protected_score_merged_v186(sc,am,8)
            sub=cand[w.select_protected_score_merged_v186(sc[cand],am[cand],8)].tolist()
            if sub!=full:
                print('synthetic gate preselection tie',seed,full,sub)
                break
        from itertools import combinations
        rng=np.random.default_rng(185)
        tests=0
        for n in (3,6,9):
            for _ in range(100):
                scores=rng.integers(-3,3,size=n)
                active=rng.random(n)<.4
                k=5
                for quota in range(k+1):
                    order=np.lexsort((np.arange(n),-scores))
                    ref=next(list(c) for c in combinations(order,min(k,n)) if sum(active[list(c)])>=min(quota,active.sum()))
                    assert w.select_protected_score_merged_v186(scores,active,quota,k)==ref
                    tests+=1
        print('independent exhaustive subset oracle',tests)
        for mask in [np.array([0,1]),np.array([0,np.nan,0])]:
            print('mask',mask,'returned',w.select_protected_score_merged_v186(np.array([3.,2.,1.]),mask,1,1))
        a,ids,X,Y,*_=p._setup_store(root,'race','demo',origin=0.,n_facts=16)
        z=np.eye(4)[0]
        def write(key,fid,value):
            w.unified_staged_worker_v186(*a,'S',key,fid,1,0,z,value*z,X,Y,ids)
        write('first',2,.35)
        ar=w.update_eligibility_atomic_v166(a[1],'S',0,1,'eligible','init')
        w.publish_membership_snapshot_v179(a[1],'demo','S',1,set(range(10)),set(range(10,16)))
        cache=w.AuthBoundCompactCacheV186(max_entries=2,max_bytes=1)
        def read(gen):
            return cache.query_dual_channel_authoritative(a[3],a[1],a[2],'S',z.astype(np.float32),1,7,3,min_auth_rev=ar,expected_store_id='demo',expected_membership_ver=1,expected_gen=gen,score_merged=True)
        before=read(1)
        print('reported',cache.total_cached_bytes(),'actual retained primary arrays',[(x.X_comp.nbytes,x.elig_ids.nbytes) for x in cache._entries.values()])
        cache=w.AuthBoundCompactCacheV186(max_entries=2)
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
        print('live stale tuple',stale[3:],'paired validator',w.evaluate_migration_metrics_v186(rows))
        for mv in range(2,32):
            w.publish_membership_snapshot_v179(a[1],'demo','S',mv,set(range(10)),set(range(10,16)))
            assert cache.query_dual_channel_authoritative(a[3],a[1],a[2],'S',z.astype(np.float32),mv,7,3,min_auth_rev=ar,expected_store_id='demo',expected_membership_ver=mv,expected_gen=2)[-1] is None
        print('retained slices',len(cache._channel_slice_cache),'store mapping',len(cache.store_id_by_key))

        print('cache after rotations',cache.inspect_actual_cached_bytes(),cache.total_cached_bytes())

        for i in range(3,8):
            write('change'+str(i),i,.45)
            assert read(i)[-1] is None
        print('real Y evictions',cache.inspect_actual_cached_bytes())
