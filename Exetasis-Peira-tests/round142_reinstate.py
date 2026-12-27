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
    parent="1253738d2a4652c628154f5265e20c08798db081"
    first="2fa98fb2de4c75135a42cbeadf77f649521775f4"
    second="198aa8ff11b9fb2469ce44e33f6a3c5286f06334"
    last="f90f14c3b97b8b00e0fcdeaaa1632424ca3bd6e5"
    wh="3f6aa040724194b7cfd973be70346366e43ffca9673b1fb81723abdaf4ae05de"
    items=[("142",first,parent,"add4197e017bf561adbdd08231fff86cda67b674ccadf27ed7c61ebf6490ab12",wh,"15ebd749ae141e3484c1a38558e48b938d3ab8e90cd8bcc483fb9b5baed4428d"),
           ("142_part2",second,first,"53a1cb699190fe6c349f14f4f5a9ea431858be65600f5087c355b7143cda9bca",wh,"bf0b2b3d15ad8e59d6373c08d675dc9e8f41e9e12244ebb1065bcf354ca6b1db"),
           ("142_part3",last,second,"c3a4aafb80e773c5249a2fff35666d8235698cde899f98bf9a43b84abf991b6c",wh,"a88c774bdaf5057f406b567d2c2a66cedb624ea99755be254e9057008cc4adf4")]
    print(sys.platform,sys.version,np.__version__,os.getenv('OPENBLAS_NUM_THREADS'))
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        for n,rev,parent,script_hash,worker_hash,expected in items:
            base=f"runs_v3/research_round{n}/"
            raw=get(base+"results.json")
            j=json.loads(raw)
            name=f"research_round{n}.py"
            script=get(name)
            assert git("rev-parse",rev+"^").decode().strip()==j["commit"]==parent
            assert digest(raw)==expected==get(base+"MANIFEST.sha256").decode().split()[0]
            assert digest(script)==j["script_sha256"]
            print(n,"verified parent, manifest, script and result")
            assert digest(script)==script_hash
            parent=rev
            assert digest(get('round142_worker.py'))==worker_hash==j.get('worker_sha256',wh) and j['all_ok']
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round134_worker','round135_worker','round136_worker','research_round126','round142_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        import sqlite3, research_round142_part2 as p, round142_worker as w
        ids=np.repeat(np.arange(32),2)
        X=np.eye(4)[ids%4]
        x,y=np.eye(4)[:2]
        proof=digest(b'external_audit_backup_origin_0.125')
        def setup(label):
            a=p._setup_origin(root,label,.125)
            try: p.unified_staged_worker_v134(*a,'S','',0,1,0,x,.3*x,X,2*X,ids)
            except ValueError as e: assert 'idempotency_key' in str(e)
            assert p.unified_staged_worker_v135(*a,'S','succ',0,1,0,x,.3*x,X,2*X,ids)['decision']=='accept'
            assert w.unified_staged_worker_v142(*a,'S','other',1,1,0,y,.3*y,X,2*X,ids)['decision']=='accept'
            return a
        def show(label,a):
            m=p.VersionedProvisionalMemoryV2.load_state(json.loads(Path(a[4]).read_text())).mem
            st=p.ImmutableIndexStoreV2.load_checkpoint(a[3])
            print(label,'eligible',w.get_row_eligibility(a[1],'S',0)['eligible'],'memory',m[0,0],'index',st._Y[0,0],'version',st._version,'top',w.retrieve_eligible_top_k(a[3],a[1],'S',x+y,1))
        def restore(a,value=.125):
            return p._reconstruct_origin_verified(*a[1:],'S',0,value*x,proof)
        a=setup('cut')
        show('quarantined',a)
        print('wrong session',w.retrieve_eligible_top_k(a[3],a[1],'other-session',x+y,1))
        print('missing db',w.retrieve_eligible_top_k(a[3],root/'missing.db','S',x+y,1))
        child="""
import os,sys,numpy as np
import research_round142_part2 as p
# First memory read in reconstruction occurs just after SQLite eligibility commit.
p.VersionedProvisionalMemoryV2.load_state=lambda *a,**kw: os._exit(73)
p._reconstruct_origin_verified(*sys.argv[1:5],'S',0,.125*np.eye(4)[0],sys.argv[5])
"""
        ec=subprocess.run([sys.executable,'-B','-c',child,*a[1:],proof],cwd=root,timeout=30).returncode
        assert ec==73
        show('exit 73 before memory change',a)
        restore(a)
        show('recovered',a)
        try: restore(a,.875)
        except Exception as e: print('same proof different value',type(e).__name__)
        show('after conflict',a)
        a=setup('later')
        restore(a)
        fresh=w.unified_staged_worker_v142(*a,'S','r_help',0,2,1,x,.3*x,X,2*X,ids)
        assert fresh['decision']=='accept'
        show('replacement',a)
        try: restore(a)
        except Exception as e: print('old reconstruction retry',type(e).__name__)
        show('after old retry',a)
        a=setup('reader')
        original=w.ImmutableIndexStoreV2.load_checkpoint
        def interleave(path):
            snap=original(path)
            w.ImmutableIndexStoreV2.load_checkpoint=staticmethod(original)
            restore(a)
            return snap
        w.ImmutableIndexStoreV2.load_checkpoint=staticmethod(interleave)
        print('overlap read',w.retrieve_eligible_top_k(a[3],a[1],'S',x+y,1))
        show('after overlap',a)
