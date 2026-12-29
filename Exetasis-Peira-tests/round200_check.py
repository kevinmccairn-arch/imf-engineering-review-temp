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
    first='39c44fddd5b1c4f88f30a418bb0e057fa0abee74'
    final='9be586442c88c54dfbddc1a4d57f18ed92c14902'
    items=[('200',first,final)]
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

            wh=digest(get("round200_worker.py"))
            print("worker",wh,"script",digest(script))
            assert wh==j.get('worker_sha256',wh)
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round200_worker','round199_worker','round198_worker','research_round197_part2','round197_worker','round196_worker','round195_worker','round194_worker','round193_worker','round192_worker','round191_worker','round190_worker','round189_worker','round185_worker','round184_worker','round183_worker','round182_worker','round181_worker','research_round181_part6','round186_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)




        import research_round200 as r, round200_worker as w
        from unittest.mock import patch
        import threading
        assert digest(raw)=='3103bd0e62c1f19bef62415dcfd22fd2c12e344a416091aefa692fa27e4dadae'
        for n in ('192','193','195'):
            path=f'runs_v3/research_round{n}_part2/results.json'
            (root/path).parent.mkdir(parents=True)
            (root/path).write_bytes(get(path))
        import sqlite3
        print('submitted',r.test_1_two_writer_rollback_eliminated(root))
        print(r.test_2_multistore_isolation(root))
        print(r.test_3_per_transition_avail(),r.test_4_strided_coverage())
        print(r.test_6_oos_frozen_utility())
        def race(i):
            # Windows only. Pause process A inside replace, after comparison.
            a,ids,X,Y,*_=r._setup_store(root,'race'+str(i),'store-W',origin=0.0,n_facts=256)
            z=np.eye(4)[0]
            meta=Path(str(a[3])+'.meta.json')
            def snap():
                db=sqlite3.connect(a[1])
                try: state=dict(db.execute('SELECT key,value FROM store_meta'))
                finally: db.close()
                m=json.loads(meta.read_text())
                return int(state['ckpt_version']),m['ckpt_version'],state['ckpt_sha256']==m['ckpt_sha256']
            def pub(j):
                r.unified_staged_worker_v186(*a,'S',f'p{j}',2+j,1,0,z,(.35+.05*j)*z,X,Y,ids)
            pub(0)
            ar=w.update_eligibility_atomic_v166(a[1],'S',0,1,'eligible','init')
            w.publish_membership_snapshot_v179(a[1],'store-W','S',1,set(range(128)),set(range(128,256)))
            pub(1)
            def pause(src,dst):
                print('A compared',snap())

                code="""import json,sys
from pathlib import Path
from round200_worker import write_sidecar_monotonic_v200, unified_staged_worker_v186
import numpy as np
a=sys.argv[1:]
ck=a[3]
ids=np.repeat(np.arange(32),2)
X=np.eye(4)[ids%4]
z=X[0]
unified_staged_worker_v186(*a,'S','p2',4,1,0,z,.45*z,X,2*X,ids)
print(write_sidecar_monotonic_v200(ck,json.loads(Path(ck+'.meta.json').read_text())))"""
                result=subprocess.check_output([sys.executable,'-B','-c',code,*a],cwd=root,timeout=30)
                print('B separate process',result.decode().strip(),snap())
                os.replace(src,dst)
            print('A resumes',w.write_sidecar_monotonic_v200(a[3],json.loads(meta.read_text()),replace_fn=pause),snap())
            c=w.AuthBoundCompactCacheV199(max_entries=4)
            ans=c.query_dual_channel_authoritative(a[3],a[1],a[2],'S',z.astype('f'),1,7,3,min_auth_rev=ar,expected_store_id='store-W',expected_membership_ver=1,expected_gen=3,score_merged=True)
            print('expected gen3 read',ans[3],ans[-1],len(ans[2]))
        if sys.platform=='win32':
            for i in range(2): race(i)
        ck=root/'fixture'
        meta=Path(str(ck)+'.meta.json')
        for label,version in [('equal conflict',3),('read error',2),('fractional',3.5)]:
            meta.write_text(json.dumps(dict(ckpt_version=3,store_id='original')))
            with (patch.object(Path,'read_text',side_effect=PermissionError(13,'test')) if label=='read error' else contextlib.nullcontext()):
                result=w.write_sidecar_monotonic_v200(ck,dict(ckpt_version=version,store_id='changed'))
            print(label,result,meta.read_text().strip())
        orig=w.AuthBoundCompactCacheV199.query_dual_channel_authoritative
        saved=[]
        def substitute(*a,**kw):
            if kw['expected_store_id']=='store-B': return saved[0]
            saved.append(orig(*a,**kw))
            return saved[-1]
        with patch.object(w.AuthBoundCompactCacheV199,'query_dual_channel_authoritative',substitute):
            sub=root/'swap'
            sub.mkdir()
            print('A output served for B',r.test_2_multistore_isolation(sub))
        for records in [{},{1:['served_ok'],3:['served_ok']},{1:['served_ok']*9+['unknown']},{2:['served_ok']*8+['transient_refusal_ok']*2}]:
            print('transition',w.evaluate_per_transition_v200(records))
        x=np.arange(8,dtype=np.uint8)
        a=np.lib.stride_tricks.sliding_window_view(x,3)
        print('overlap',a.shape,a.strides,w.strided_coverage_bytes_v200(a),'actual',len(set(a.flat)))
        class Fake:
            def __init__(self,**kw): self._channel_slice_cache={}
            def query_dual_channel_authoritative(self,*args,**kw):
                n=int(kw['expected_store_id'].split('-')[-1])
                m=int(.65*n)
                ids=np.r_[0:7,m:m+3] if correct_ids else np.zeros(10,dtype=int)
                return [],[],ids,999,999,999,[],None
        data={'D':np.arange(100000,0,-1,dtype='f')[:,None],'Q':np.ones((8,1),'f')}
        with patch.object(r,'AuthBoundCompactCacheV199',Fake),patch.object(r,'_build_bound_store',return_value=('','','',1)),patch.object(np,'load',return_value=data):
            for correct_ids in [True,False]:
                try: print('timing, IDs correct?',correct_ids,'wrong metadata passed?',r.test_7_oracle_validated_latency(root)['ok'])
                except AssertionError: print('timing, IDs correct?',correct_ids,'rejected by assertion')
