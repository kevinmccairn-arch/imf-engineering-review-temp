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
    chain="b4edc7b07f75fbdff9c26dda5f380c524ed621c0 115b2ad9a623e6cc3b5330efef1dbc4094e47623 a737be0d37e6aaac919daee572a8f7197b8d0046 4bca2ba971c8787b7de53f8ea0ba0218bb9c20aa 63dc053d13c96dac32926b60791046af3b1a2971 45fc876d5609f906083a437db93f0353529ee5a7".split()
    items=[(name,chain[i],chain[i-1]) for name,i in zip(["180","180_part2","180_part3","180_part4","180_part5","180_part6","180_part7"],[1,1,2,2,3,4,5])]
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

            wh=digest(get("round180_worker.py"))
            print("worker",wh,"script",digest(script))
            assert digest(get('round180_worker.py'))==wh==j.get('worker_sha256',wh) and j['all_ok']
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round180_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import research_round158 as p, round180_worker as w



        import research_round180 as r, research_round180_part3 as dynamic
        for res in (r.test_item1_bounded_cache_1000_rotations(root),r.test_item2_complete_validator()):
            print('original control',res)
            assert res['ok']
        dynamic.OUT_DIR=root/'dyn_results'
        dynamic._git_head=lambda:rev
        assert dynamic.main()==0
        validate=w.evaluate_migration_metrics_v180
        ok=dict(got_gen=1,exp_gen=1,got_mv=2,exp_mv=2,got_act=[1],exp_act=[1],got_dor=[2],exp_dor=[2],reason=None,expected_refusal=False)
        ref=dict(ok,expected_refusal=True,reason='unrelated',expected_reason='membership_ver_mismatch',got_act=[],got_dor=[],exp_act=[],exp_dor=[])
        print('wrong refusal reason',validate([ok,ref]))
        print('wrong authority and revisions',validate([dict(ok,got_auth_rev=1,exp_auth_rev=2,got_revs=[1,2],exp_revs=[2,2])]))
        a,ids,X,Y,*_=p._setup_store(root,'move','demo',origin=0.,n_facts=16)
        z=np.eye(4)[0]
        w.unified_staged_worker_v180(*a,'S','m0',0,1,0,z,.4*z,X,Y,ids)
        ar=w.update_eligibility_atomic_v166(a[1],'S',0,1,'eligible','init')
        cache=w.AuthBoundCompactCacheV180(max_entries=2)
        def read(mv,gen=1):
            return cache.query_dual_channel_authoritative(a[3],a[1],a[2],'S',z.astype(np.float32),mv,7,3,min_auth_rev=ar,expected_store_id='demo',expected_membership_ver=mv,expected_gen=gen)

        for i in (1,2,3):
            active=set(range(10))-{i}
            w.publish_membership_snapshot_v179(a[1],'demo','S',i,active,set(range(16))-active)
        for i in (1,2,1,3):
            assert read(i)[-1] is None
        print('1 2 1 3 retained memberships',[k[2] for k in cache._membership_cache], 'slices',[k[1] for k in cache._channel_slice_cache])
        print('expected_gen=1.5',read(3,1.5)[-1],read(3,1.5)[2].tolist())
        print('explicit v1 after v3',read(1)[2].tolist())
