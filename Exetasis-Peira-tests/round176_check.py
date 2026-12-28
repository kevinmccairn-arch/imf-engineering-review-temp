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
    wh="8dded08fbe5d62fac2c3e0dec7873584e9ea7bfac916df490fb6257c2834e3f1"
    chain=["14a9f2afb230e0fca9b3205ea56b110a8e29bdae","df85e2e4113b43001482513f95a3a69254536427","0f7bcfd5e5439bb8074db553694bb7c0f829bd6c","22473fe37faf8ecf215b35b8c3122b8c899a3b73"]
    items=[(name,chain[i],chain[i-1]) for name,i in zip(["176","176_part2","176_part3","176_part4","176_part5"],[1,1,2,2,3])]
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
            assert digest(get('round176_worker.py'))==wh==j.get('worker_sha256',wh) and j['all_ok']
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round176_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import research_round158 as p, round176_worker as w
        import sqlite3, threading, concurrent.futures



        import research_round176 as r
        for fn in [r.test_item1_single_snapshot_7_3,r.test_item2_disclosure_counter,r.test_item3_independent_oracle]:
            d=root/fn.__name__
            d.mkdir()
            result=fn() if fn==r.test_item2_disclosure_counter else fn(d)
            print(fn.__name__,result)
            assert result['ok']
        print('zero-loss upper',1-.05**(1/696),'hit rate',637/888)
        # Reproduce sample intersections on sorted ID positions conditional on the reported common pool.
        def draw(seed):
            arr=list(range(5500))
            np.random.default_rng(seed).shuffle(arr)
            return set(arr[:1600])
        s173=set(range(1600))
        s174=draw(174800)
        s176=draw(176400)
        print('rank overlap 173/174',len(s173&s174),'176 vs 173,174,union',len(s176&s173),len(s176&s174),len(s176&(s173|s174)))
        a,ids,X,Y,*_=p._setup_store(root,'dual','dual-store',origin=0.,n_facts=16)
        z=np.eye(4)[0]
        w.unified_staged_worker_v176(*a,'S','p1',0,1,0,z,.5*z,X,Y,ids)
        def auth(fid,flag,tag):
            return w.update_eligibility_atomic_v166(a[1],'S',fid,flag,'eligible' if flag else 'revoked',tag)
        auth(0,1,'allow')
        floor=auth(10,0,'block')
        history={floor:{10}}
        cache=w.AuthBoundCompactCacheV176(max_entries=4)
        def query(minimum):
            return cache.query_dual_channel_atomic(a[3],a[1],a[2],'S',z.astype(np.float32),set(range(10)),set(range(10,16)),7,3,min_auth_rev=minimum,expected_store_id='dual-store')
        n=0
        bad=0
        refusals=0
        seen=set()
        def check(res,minimum):
            global n,bad,refusals
            n+=1
            act,dor,both,g,ar,revs,reason=res
            if reason:
                refusals+=1
                return
            seen.add(ar)
            # Fact 0 has sole positive score. All remaining ties sort by ascending ID.
            blocked=history[ar]
            expected_a=[i for i in range(10) if i not in blocked][:7]
            expected_d=[i for i in range(10,16) if i not in blocked][:3]
            ref=expected_a+expected_d
            bad+=int(g!=1 or ar<minimum or act.tolist()!=expected_a or dor.tolist()!=expected_d or both.tolist()!=ref or revs!=[int(i==0) for i in ref])
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
            for j in range(100):
                old=floor
                gate=threading.Barrier(9,timeout=30)
                def read():
                    gate.wait()
                    return [query(old) for _ in range(12)]
                tasks=[pool.submit(read) for _ in range(8)]
                gate.wait()
                block,allow=(0,10) if j%2==0 else (10,0)
                mid=auth(block,0,'block'+str(j))
                history[mid]={0,10}
                floor=auth(allow,1,'allow'+str(j))
                history[floor]={block}
                for task in tasks:
                    for response in task.result():
                        check(response,old)
                for _ in range(4):
                    check(query(floor),floor)
        print('concurrent and post-update calls',n,'bad tuples',bad,'refusals',refusals,'distinct authority revisions',len(seen),'hits',cache.hits,'builds',cache.rebuilds,'evictions',cache.evictions)
        assert n==10000 and bad==refusals==0
