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
    rev='057f5be48c603a83c3a057a8b36b2c856c0a715f'
    print(sys.platform,sys.version,np.__version__)
    with tempfile.TemporaryDirectory(dir=Path.cwd()) as td:
        root=Path(td)
        commits=git('rev-list','--reverse','1f183af..'+rev).decode().split()
        assert len(commits)==2
        for i,suffix in enumerate(['phaseA','phaseB','phaseC','part4']):
            n='208_'+suffix
            rev=commits[[0,0,0,1][i]]
            base='runs_v3/research_round'+n+'/'
            j=json.loads(get(base+'results.json'))
            assert j['commit']==git('rev-parse',rev+'^').decode().strip()
            name='research_round'+n+'.py'
            script=get(name)
            assert digest(script)==j['script_sha256']
            wh=digest(get('round208_worker.py'))
            assert wh==j['worker_sha256']=='bbb3fef8c5ef17ff991d8a6d3cc581edb671809cc02e2fd38250a4701c7010be'
            print('worker match',wh==j['worker_sha256'],wh,'declared',j['worker_sha256'])
            lines=get(base+'MANIFEST.sha256').decode().splitlines()
            for line in lines:
                h,file=line.split()
                assert digest(get(base+file))==h
            print(n,rev,len(lines),'manifest and script verified',digest(get(base+'results.json')))
            (root/name).write_bytes(script)
        for name in ['round208_worker','round207_worker','round206_worker','round205_worker','round204_worker','round203_worker','round202_worker','round201_worker','round200_worker','round199_worker','round198_worker','research_round197_part2','round197_worker','round196_worker','round195_worker','round194_worker','round193_worker','round192_worker','round191_worker','round190_worker','round189_worker','round185_worker','round184_worker','round183_worker','round182_worker','round181_worker','research_round181_part6','round186_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        import round208_worker as w, sqlite3
        from research_round158 import _setup_store
        def sql(p,s):
            with contextlib.closing(sqlite3.connect(p)) as con: return con.execute(s).fetchall()
        def state(a):
            db=dict(sql(a[1],'select key,value from store_meta'))
            m=json.loads(Path(a[3]+'.meta.json').read_text())
            return dict(db=db.get('ckpt_version'),side=m['ckpt_version'],journal=sql(a[2],'select version from publications'),charges=sql(a[0],'select count(*) from reservations'),sha=digest(Path(a[3]).read_bytes())[:10],mem=digest(Path(a[4]).read_bytes())[:10])
        def seed(tag,fid=2):
            a,ids,X,Y,z,*_=_setup_store(root,tag,tag,origin=0.,n_facts=128)
            def stage(key,fact,**kw):
                return w.unified_staged_worker_v208(*a,'S',key,fact,1,0,z,.35*z,X,Y,ids,**kw)
            w.unified_staged_worker_v186(*a,'S','p0',fid,1,0,z,.35*z,X,Y,ids)
            if tag=='control': print('sidecar fields',sorted(json.loads(Path(a[3]+'.meta.json').read_text())))
            return a,stage
        for label,kw in [('equal',dict(ckpt_version=1)),('stale',dict(ckpt_version=0)),('implicit',{}),('control',dict(ckpt_version=2))]:
            a,stage=seed(label)
            print(label,'before',state(a))
            try:
                res=stage('p1',3,**kw)
                print(label,{k:v for k,v in res.items() if k!='staged_out'},'after',state(a))
            except Exception as e: print(label,repr(e),state(a))
        a,_=seed('A')
        b,_=seed('B',6)
        act=set(range(64))
        eligible=set(range(128))
        ar=w.update_eligibility_atomic_v166(a[1],'S',0,1,'eligible','init')
        w.publish_membership_snapshot_v179(a[1],'A','S',1,act,eligible-act)
        cache=w.AuthBoundCompactCacheV208()
        q=np.eye(4,dtype=np.float32)[0]
        sha=digest(Path(a[3]).read_bytes())
        def read(ck=a[3],pool=eligible,g=1,m=1,r=ar,expected=sha,active=act):
            return cache.query_bound_snapshot_v208(ck,a[1],q,active,pool,{2:1},7,3,'A',g,m,r,expected_ckpt_sha256=expected)
        clean=read()
        print('clean',clean)
        print('foreign ckpt pinned',read(ck=b[3]))
        print('foreign ckpt optional digest omitted',read(ck=b[3],expected=None))
        print('future',read(g=99,m=77,r=66))
        for tag,x in [('mismatched-origin',dict(clean,inner_store_id='B')),('reversed',dict(clean,comb=clean['comb'][::-1])),('refusal with data',dict(clean,reason='refused')),('digest',dict(clean,ckpt_sha256='x'))]:
            print(tag,w.validate_response_schema_v208(x))
        newact=act-{2}
        w.publish_membership_snapshot_v179(a[1],'A','S',2,newact,eligible-newact)
        print('migration stale set',read(m=2))
        print('migration current set',read(m=2,active=newact))
        ar2=w.update_eligibility_atomic_v166(a[1],'S',2,0,'revoked','r1')
        print('recorded revision',ar2)
        print('stale eligibility',read(m=2,r=ar2,active=newact))
        print('updated eligibility',read(m=2,r=ar2,active=newact,pool=eligible-{2}))
        prev=cache.query_with_provenance_v207(a[3],a[1],a[2],'S',q,2,7,3,ar2,'A',2,1)
        print('v207 comparison',prev)
        a,ids,X,Y,z,*_=_setup_store(root,'fresh','fresh',origin=0.,n_facts=128)
        print('fresh version',json.loads(Path(a[3]+'.meta.json').read_text())['ckpt_version'])
        r=w.unified_staged_worker_v208(*a,'S','p0',2,1,0,z,.35*z,X,Y,ids,ckpt_version=1)
        print('fresh v208',r.get('ok'),r.get('reason'),state(a))
        import research_round208_phaseC as c
        c.OUT_DIR.mkdir(parents=True,exist_ok=True)
        for src in ('192_part2','193_part2','195_part2'):
            rel='runs_v3/research_round'+src+'/results.json'
            path=root/rel
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(get(rel))
        actual=c._item12_and_13()
        archived=json.loads(get('runs_v3/research_round208_phaseC/results.json'))
        print('historical utility matches',any(v.get('utility_frontier')==actual['utility_frontier'] for v in archived.values() if isinstance(v,dict)))
