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
    rev='1f183af52683533953e10d7f0617197b4220188b'
    print(sys.platform,sys.version,np.__version__)
    with tempfile.TemporaryDirectory(dir=Path.cwd()) as td:
        root=Path(td)
        commits=git('rev-list','--reverse','d8629f0..'+rev).decode().split()
        assert len(commits)==2
        for i,suffix in enumerate(['phaseA','phaseB','phaseC']):
            n='207_'+suffix
            rev=commits[[0,1,1][i]]
            base='runs_v3/research_round'+n+'/'
            j=json.loads(get(base+'results.json'))
            assert j['commit']==git('rev-parse',rev+'^').decode().strip()
            name='research_round'+n+'.py'
            script=get(name)
            assert digest(script)==j['script_sha256']
            wh=digest(get('round207_worker.py'))
            assert wh==j['worker_sha256']=='cf111cf30e462fe57611b7d269bcb52824ecfd5471da83566f4e5ed924ba4dca'
            print('worker match',wh==j['worker_sha256'],wh,'declared',j['worker_sha256'])
            lines=get(base+'MANIFEST.sha256').decode().splitlines()
            for line in lines:
                h,file=line.split()
                assert digest(get(base+file))==h
            print(n,rev,len(lines),'manifest and script verified',digest(get(base+'results.json')))
            (root/name).write_bytes(script)
        for name in ['round207_worker','round206_worker','round205_worker','round204_worker','round203_worker','round202_worker','round201_worker','round200_worker','round199_worker','round198_worker','research_round197_part2','round197_worker','round196_worker','round195_worker','round194_worker','round193_worker','round192_worker','round191_worker','round190_worker','round189_worker','round185_worker','round184_worker','round183_worker','round182_worker','round181_worker','research_round181_part6','round186_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        import round207_worker as w
        from research_round158 import _setup_store
        from research_round207_phaseB import _oracle_channels
        cache=w.AuthBoundCompactCacheV207(max_entries=4)
        for bits in range(1,8):
            sid='mix'+str(bits)
            a,ids,X,Y,z,*_=_setup_store(root,sid,sid,origin=0.,n_facts=256)
            w.unified_staged_worker_v186(*a,'S','p0',2,1,0,z,.35*z,X,Y,ids)
            ar=w.update_eligibility_atomic_v166(a[1],'S',0,1,'eligible','init')
            pool=set(range(256))
            act=set(range(128))
            eligible=pool.copy()
            gen=mv=1
            revs={2:1}
            w.publish_membership_snapshot_v179(a[1],sid,'S',mv,act,pool-act)
            q=z.astype(np.float32)
            def read():
                with np.load(a[3]) as obj:
                    gold=_oracle_channels(obj['Y'],q,act,eligible,revs)
                res=cache.query_with_provenance_v207(a[3],a[1],a[2],'S',q,mv,7,3,ar,sid,mv,gen)
                good=all(np.array_equal(res[key],v) for key,v in zip(['act','dor','comb','revs'],gold))
                good=good and (res['gen'],res['mv'],res['auth_rev'],res['inner_store_id'],res['actual_store_id'],res['reason'])==(gen,mv,ar,sid,sid,None)
                if not good: print('expected',gen,mv,ar,gold,'got',res)
                return good
            before=read()
            if bits&1:
                w.unified_staged_worker_v186(*a,'S','p1',3,1,0,z,.40*z,X,Y,ids)
                gen=2
                revs[3]=1
            if bits&2:
                mv=2
                act=(act-{2,3})|{128,129}
                w.publish_membership_snapshot_v179(a[1],sid,'S',mv,act,pool-act)
            if bits&4:
                winner=3 if bits&1 else 2
                ar=w.update_eligibility_atomic_v166(a[1],'S',winner,0,'revoked','test')
                eligible.remove(winner)
            print('bits',bits,'initial',before,'after',read(),'repeat',read())
