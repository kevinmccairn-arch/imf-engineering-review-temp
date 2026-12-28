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
    chain="e4c01e6088358cd2bcf498372cd4237c5dc01b6f acc7e6a70d1dd0874dcb99a3dc997b72e0d3a08d 403ae34f7272a16e497c27bc3605c139ac93e50f 22347072c992ed58f0f1fd4a91b506430990bfab 686e6fa570da4c3e51a6eb1823a4f160e6cb842d b4edc7b07f75fbdff9c26dda5f380c524ed621c0".split()
    items=[(name,chain[i],chain[i-1]) for name,i in zip(["179","179_part2","179_part4","179","179","179_part3","179_part5","179_part6"],[1,1,2,3,4,4,5,5])]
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

            wh=digest(get("round179_worker.py"))
            print("worker",wh,"script",digest(script))
            assert digest(get('round179_worker.py'))==wh==j.get('worker_sha256',wh) and j['all_ok']
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round179_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import research_round158 as p, round179_worker as w


        import research_round179 as r
        for res in (r.test_item1_authoritative_membership(root),r.test_item2_iar_metrics()):
            print('original control',res['ok'])
            assert res['ok']
        validate=w.evaluate_migration_metrics_v179
        row=dict(got_gen=1,exp_gen=1,got_mv=2,exp_mv=2)
        print('missing both ID fields',validate([row]))
        ok=dict(row,got_act=[1],exp_act=[1],got_dor=[2],exp_dor=[2])
        print('refusal carrying IDs',validate([ok,dict(ok,expected_refusal=True,reason='unrelated')]))
        print('one missing at experiment threshold',validate([ok]*1599+[dict(row,reason='unexpected')],min_availability=.999))
        a,ids,X,Y,*_=p._setup_store(root,'move','demo',origin=0.,n_facts=16)
        z=np.eye(4)[0]
        w.unified_staged_worker_v179(*a,'S','m0',0,1,0,z,.4*z,X,Y,ids)
        ar=w.update_eligibility_atomic_v166(a[1],'S',0,1,'eligible','init')
        cache=w.AuthBoundCompactCacheV179(max_entries=2)
        def read(mv,gen=1):
            return cache.query_dual_channel_authoritative(a[3],a[1],a[2],'S',z.astype(np.float32),mv,7,3,min_auth_rev=ar,expected_store_id='demo',expected_membership_ver=mv,expected_gen=gen)
        for i in range(1,21):
            active=set(range(10))-{i%10}
            w.publish_membership_snapshot_v179(a[1],'demo','S',i,active,set(range(16))-active)
            ans=read(i)
            assert ans[-1] is None and set(ans[0])<=active and not set(ans[1])&active
        print('max_entries',cache.max_entries,'entries',len(cache._entries),'membership',len(cache._membership_cache),'slices',len(cache._channel_slice_cache))
        print('expected_gen=1.5',read(20,1.5)[2].tolist())
        print('explicit v1 after v20',read(1)[2].tolist())
        curve=json.loads(get('runs_v3/research_round179_part2/results.json'))['allocation_curve']
        for x in curve:
            lo,hi=0,float('inf')
            for y in curve:
                gap=x['H_D']-y['H_D']
                if gap>0: lo=max(lo,(y['H_A']-x['H_A'])/gap)
                if gap<0: hi=min(hi,(y['H_A']-x['H_A'])/gap)
            print('k_D',x['k_D'],'optimal w', (lo,hi) if lo<=hi else 'never')
