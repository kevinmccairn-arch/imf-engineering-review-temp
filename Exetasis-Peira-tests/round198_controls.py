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
    first='2155782b10480f59c5b267fd55703d746e2bee9d'
    final='644416ecc1dd44ad38964896f70696ff78f92ae6'
    items=[('198',first,final)]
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

            wh=digest(get("round198_worker.py"))
            print("worker",wh,"script",digest(script))
            assert wh==j.get('worker_sha256',wh)
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round198_worker','research_round197_part2','round197_worker','round196_worker','round195_worker','round194_worker','round193_worker','round192_worker','round191_worker','round190_worker','round189_worker','round185_worker','round184_worker','round183_worker','round182_worker','round181_worker','research_round181_part6','round186_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        import research_round198 as r, mmap, inspect
        from unittest.mock import patch
        # Move nine background scores above both contenders. Change only tie order.
        source=inspect.getsource(r.test_5_doc_id_rank_instability)
        source=source.replace('bg = bg_scores *','bg_scores[:9,0] = np.linspace(0.72,0.88,9)\n    bg = bg_scores *')
        source=source.replace('order_flips = 0','ties = reversals = order_flips = 0')
        source=source.replace('id64 =','ties += int(s32[0]==s32[1])\n            reversals += int(s32[1]>s32[0])\n            id64 =')
        source=source.replace('{"order_flips":','{"ties":ties,"reversals":reversals,"order_flips":')
        for key in ('i','-i'):
            env=dict(vars(r))
            exec(source.replace(', i))[:10]',', '+key+'))[:10]'),env)
            print('boundary tie-key',key,env['test_5_doc_id_rank_instability']()['rows'])
        def mem():
            g=mmap.ALLOCATIONGRANULARITY
            f=root/'maps.bin'
            f.write_bytes(bytes(2*g))
            a,b=[np.memmap(f,dtype='u1',mode='r',offset=x,shape=(n,)) for x,n in [(0,512),(g,1024)]]
            print('extent',f.stat().st_size,'handle lengths',len(a.base),len(b.base))
            for name,v in [('ab',[a,b]),('ba',[b,a]),('even',[a[::2]]),('even memoryview',[memoryview(a)[::2]])]:
                try: print(name,r.accounting_report_v197(v))
                except Exception as e: print(name,type(e).__name__,str(e))
        mem()
        # Exercise only the timing gate, with a tiny synthetic fixture and no serving.
        class Refuses:
            def __init__(self,**kw):
                self._channel_slice_cache={}
                self.cold='max_bytes' in kw
                self.i=0
            def query_dual_channel_authoritative(self,*a,**kw):
                import time
                self.i+=1
                time.sleep(.025 if self.cold else (.012 if self.i%2==0 else .001))
                return [],[],[],-1,-1,-1,[],'generation_mismatch'
        with patch.object(r,'AuthBoundCompactCacheV198',Refuses),patch.object(r,'_build_bound_store',return_value=('','','',1)),patch.object(np,'load',return_value={'D':np.zeros((12,4)),'Q':np.zeros((12,4))}):
            print('synthetic all-refusal timing control',r.test_7_y_decomp(root))
