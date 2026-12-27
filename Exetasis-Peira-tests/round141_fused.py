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
    parent="5b25de4a24ae85a987538ca71e11e7665cba8fe8"
    first="a30343bb3b2a09a8471d30cb4b70870e602b4763"
    second="549abb3155a5f8580fa32878809fccd55c674305"
    last="1253738d2a4652c628154f5265e20c08798db081"
    wh="091541b87c59b53dcbe39ed8a8b306227d06ee5de500c5140c4aaeed16fca20c"
    items=[("141",first,parent,"ee520d034ee948b5f4575d69f2338d9cc50ddf329c5b4e6595a08254e229637e",wh,"a15268f7cd9a7b196940b9e0fef6be5df72d9061450390e0b7c5b56249113b59"),
           ("141_part2",second,first,"f5b7e4ba033c280a914f19687632daebc3a283d9d297d589beddaa2b94cd5064",wh,"1d4e50b59897ccc23af0c41d823b4e6553de26e4c2a51ab1c684a51014f09800"),
           ("141_part3",last,second,"550a9a644d09a91bf521529b2059587f1f111bf22530e8c826d92addcbc9bbef",wh,"ac7af4768877d1f46a39e96a1190cf66b6cfb53d22a50a7cdba0c5ed20fc33bc")]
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
            assert digest(get('round141_worker.py'))==worker_hash==j.get('worker_sha256',wh) and j['all_ok']
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round134_worker','round135_worker','round136_worker','research_round126','round141_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        import research_round141_part3 as c, ctypes as ct, _ctypes, time
        from manifold_v1 import _norm_rows as norm
        zig=Path(sys.argv[2]) if len(sys.argv)>2 else Path.home()/'AppData/Local/Temp/ep141-compiler/ziglang/zig.exe'
        os.environ['ZIG_GLOBAL_CACHE_DIR']=str(root/'cache')
        (root/'score.c').write_text(c._C_SOURCE.replace('void fused_', '__declspec(dllexport) void fused_'))
        subprocess.run([str(zig),'cc','-O3','-march=native','-shared','score.c','-o','score.dll'],cwd=root,check=True)
        lib=ct.CDLL(str(root/'score.dll'))
        fn=lib.fused_int4_dot_norm_f64
        fn.argtypes=[ct.c_void_p]*5+[ct.c_int64,ct.c_int64,ct.c_float]
        fn.restype=None
        def test(name,D,Q):
            n,d=D.shape
            pk,sc=c._pack_int4(D)
            orig=c._unpack_int4(pk,sc)
            dec=norm(orig).astype(np.float32)
            assert np.array_equal(orig,c._unpack_int4_lut_unified(pk,sc))
            scales=sc.ravel().astype(np.float32)
            inv=(1/np.maximum(np.linalg.norm(orig,axis=1),1e-12)).astype(np.float32)
            r=np.nextafter(np.linalg.norm(D.astype(float)-dec.astype(float),axis=1).astype(np.float32),np.float32(np.inf)).astype(float)
            nx=np.linalg.norm(D.astype(float),axis=1)
            nh=np.linalg.norm(dec.astype(float),axis=1)
            u=2**-24
            gamma=d*u/(1-d*u)
            ref=(Q.astype(float)@D.astype(float).T).argmax(axis=1)
            h=np.empty(n,dtype=float)
            perf=[]
            for i,q in enumerate(Q):
                def scan():
                    fn(pk.ctypes.data,scales.ctypes.data,inv.ctypes.data,q.ctypes.data,h.ctypes.data,n,d//2,c._REF_ZERO_OFFSET)
                def direct():
                    return D@q
                def measure(f):
                    t=time.perf_counter()
                    f()
                    return 1000*(time.perf_counter()-t)
                if i%2: a,b=measure(scan),measure(direct)
                else: b,a=measure(direct),measure(scan)
                t=time.perf_counter()
                nq=np.linalg.norm(q.astype(float))
                rad=nq*r+gamma*nq*(nx+nh)+4*u*np.abs(h)
                ids=np.argpartition(-h,15)[:16]
                B=float(np.max(D[ids]@q))
                cut=max(B,np.max(h-rad))-gamma*nq*np.max(nx[ids])-4*u*abs(B)
                keep=np.flatnonzero(h+rad>=cut)
                got=keep[(D[keep].astype(float)@q.astype(float)).argmax()]
                total=a+1000*(time.perf_counter()-t)
                perf.append([a,b,total,np.max(np.abs(h-(dec@q))),len(keep),got!=ref[i],h.argmax()!=ref[i]])
            v=np.array(perf)
            print(name,len(Q),'max score diff',v[:,3].max(),'mean candidates',v[:,4].mean(),'rerank misses',int(v[:,5].sum()),'raw misses',int(v[:,6].sum()))
            print('ms p50/p95, fused scan, direct scan, fused + bounds + FP64 rerank',np.percentile(v[:,:3],[50,95],axis=0).round(3).tolist())
        try:
            rng=np.random.default_rng(141600)
            D=norm(rng.normal(size=(100000,384))).astype(np.float32)
            Q=norm(D[:50]+.1*rng.normal(size=(50,384))).astype(np.float32)
            test('original',D,Q)
            D=np.ones((32,384))
            D[0,0]=7
            D=norm(D).astype(np.float32)
            test('counterexample',D,D[:1])
            C=norm(rng.normal(size=(100,384))).astype(np.float32)
            D=norm(np.repeat(C,100,axis=0)+.003*rng.normal(size=(10000,384))).astype(np.float32)
            D[1::2]=D[::2]
            Q=norm(C+.02*rng.normal(size=C.shape)).astype(np.float32)
            test('duplicates',D,np.vstack([np.zeros_like(Q[:1]),Q*.001,Q,Q*1000]))
        finally: _ctypes.FreeLibrary(lib._handle)
