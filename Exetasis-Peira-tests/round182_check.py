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
    chain="4b2290c68214b2e9f80036e11346537667e359c9 b9c9648b4b6b76d6c96b59317e8f885fd30e3592 b8ca7cc90bcb507550ea217b88a3ae3b3bafcc5b 3ef4d74158e6b7565795506fba3ed7831c48b66e".split()
    items=[(name,chain[i],chain[i-1]) for name,i in zip(["182_phase1","182_phase2","182_phase3","182_phase4","182_followup","182_caveats"],[1,1,1,1,2,3])]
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

            wh=digest(get("round182_worker.py"))
            print("worker",wh,"script",digest(script))
            print('reported worker',j.get('worker_sha256'),'all_ok',j.get('all_ok'))
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round181_worker','research_round181_part6','round182_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import research_round158 as p, round182_worker as w





        import research_round182_phase1 as r, research_round182_followup as f

        for test in [r.test_1_hard_byte_ceiling,r.test_2_cross_store_lru_isolation,r.test_3_4_validator_and_store_oracle,f.test_live_score_merged_revocation]:
            print(test.__name__,test() if test in (f.test_live_score_merged_revocation,r.test_3_4_validator_and_store_oracle) else test(root))
        from round181_worker import AuthBoundCompactCacheV180
        from unittest.mock import patch
        a,ids,X,Y,*_=p._setup_store(root,'race','demo',origin=0.,n_facts=16)
        z=np.eye(4)[0]
        def write(key,fid,value):
            w.unified_staged_worker_v182(*a,'S',key,fid,1,0,z,value*z,X,Y,ids)
        write('first',2,.35)
        ar=w.update_eligibility_atomic_v166(a[1],'S',0,1,'eligible','init')
        w.publish_membership_snapshot_v179(a[1],'demo','S',1,set(range(10)),set(range(10,16)))
        cache=w.AuthBoundCompactCacheV182(max_entries=2,max_bytes=1)
        def read(gen):
            return cache.query_dual_channel_authoritative(a[3],a[1],a[2],'S',z.astype(np.float32),1,7,3,min_auth_rev=ar,expected_store_id='demo',expected_membership_ver=1,expected_gen=gen,score_merged=True)
        before=read(1)
        print('reported',cache.total_cached_bytes(),'actual retained primary arrays',[(x.X_comp.nbytes,x.elig_ids.nbytes) for x in cache._entries.values()])
        cache=w.AuthBoundCompactCacheV182(max_entries=2)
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
        print('concurrent',r.test_5_concurrent_64k(root))
