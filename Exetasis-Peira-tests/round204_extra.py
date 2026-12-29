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
        import round204_worker as w, research_round204_part4 as p
        ck=root/'meta_test.npz'
        ck.write_bytes(b'fixture')
        for i in [1,2]:
            print('version only',i,w.write_sidecar_v204(ck,{'ckpt_version':i},allow_create=i==1))
        for phase,n in [('stable_gen1',99),('transition_1_to_2',89),('transition_1_to_2',90)]:
            print(phase,n,p._validate_accounting([dict(req_id=i,phase=phase) for i in range(100)],[dict(req_id=i,status='served' if i<n else 'refused') for i in range(100)]))
        # Exhaust small distinct score orders by using increasing global ID as rank.
        from itertools import product
        comparisons=gains=0
        for groups in product('ADad', repeat=7):
            # uppercase is present in reduced. lowercase is a new unjudged competitor.
            for k in (1,2,3,4):
                for protected in range(k+1):
                    def dormant(full):
                        pool=[i for i,g in enumerate(groups) if full or g.isupper()]
                        keep=[i for i in pool if groups[i].upper()=='A'][:protected]
                        chosen=keep+[i for i in pool if i not in keep][:k-len(keep)]
                        return {i for i in chosen if groups[i]=='D'}
                    comparisons+=1
                    gains+=int(bool(dormant(True)-dormant(False)))
        print('original dormant IDs newly selected after expansion',gains,'of',comparisons)
        assert gains==0
