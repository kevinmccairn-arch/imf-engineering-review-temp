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
    parent="1276e749a9ac3407ef4504f713f8f54088d0b29f"
    items=[("138","b8b66501d5ede5d8525203d8618b335052043aff","9da1ebdc056a25c04a467ef8cbcfd67c5eb4550cb4bc5a08e9d13b8ada3a8a63"),
           ("138_part2","df656c97b327c7ae01a24d14eb7c313659f70c23","12b5dd2cf436ddf3bd41c31ade493b567226a1cd8f01aec6b9b0530e504606dc")]
    hashes=["bb1acef7ba6fd82f24d058235528a868004b1f1f60f8a21f2400f7db8f06a86d","a075c3effd420a99049d8d59dfd0f41bdef7c2b5bc853c4460c3771b78cab5e5"]
    print(sys.platform,sys.version,np.__version__,os.getenv('OPENBLAS_NUM_THREADS'))
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        for n,rev,expected in items:
            base=f"runs_v3/research_round{n}/"
            raw=get(base+"results.json")
            j=json.loads(raw)
            name=f"research_round{n}.py"
            script=get(name)
            assert git("rev-parse",rev+"^").decode().strip()==j["commit"]==parent
            assert digest(raw)==expected==get(base+"MANIFEST.sha256").decode().split()[0]
            assert digest(script)==j["script_sha256"]
            print(n,"verified parent, manifest, script and result")
            assert digest(script)==hashes.pop(0)
            parent=rev
            assert digest(get('round138_worker.py'))=='acc2c0d775eba722ac438c5a9ace495953530db91e40de2cc81ef72b3830de5b'
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round134_worker','round135_worker','round136_worker','research_round126','round138_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        import research_round138 as r
        rng=np.random.default_rng(138910)
        D=r._norm_rows(rng.normal(size=(10000,384))).astype(np.float32)
        Q=r._norm_rows(D[:300]+.35*rng.normal(size=(300,384))).astype(np.float32)
        pk,sc=r._pack_int4(D)
        Dh=r._norm_rows(r._unpack_int4(pk,sc)).astype(np.float32)
        res=np.linalg.norm((D-Dh).astype(np.float64),axis=1).astype(np.float32)
        def compare(D,Dh,res,Q):
            for scale in (1.,1000.):
                q=Q*np.float32(scale)
                H=q@Dh.T
                truth=np.argmax(q@D.T,axis=1)
                seed=np.argpartition(-H,15,axis=1)[:,:16]
                B=np.array([max(D[c]@v) for c,v in zip(seed,q)])
                for label,radius in [('Q4',res),('scaled',np.linalg.norm(q.astype(np.float64),axis=1)[:,None]*res)]:
                    cutoff=np.maximum((H-radius).max(1),B)-1e-5
                    keep=H+radius>=cutoff[:,None]
                    keep[np.arange(len(q))[:,None],seed]=True
                    print(scale,label,'excluded FP32 winners',sum(~keep[np.arange(len(q)),truth]),'of',len(q))
        print('original')
        compare(D,Dh,res,Q)
        print('near duplicates')
        C=r._norm_rows(rng.normal(size=(100,384))).astype(np.float32)
        A=r._norm_rows(np.repeat(C,100,axis=0)+.003*rng.normal(size=D.shape)).astype(np.float32)
        V=r._norm_rows(C[rng.integers(0,100,300)]+.02*rng.normal(size=Q.shape)).astype(np.float32)
        Ah=r._norm_rows(r._unpack_int4(*r._pack_int4(A))).astype(np.float32)
        compare(A,Ah,np.linalg.norm((A-Ah).astype(np.float64),axis=1).astype(np.float32),V)
        # Duplicate all rows; test whether equal scores return the first ID.
        D=np.vstack([D,D])
        Dh=np.vstack([Dh,Dh])
        res=np.tile(res,2)
        diff=0
        for x in Q:
            h=Dh@x
            seed=np.argpartition(-h,15)[:16]
            scores=D[seed]@x
            best=int(seed[scores.argmax()])
            cand=np.flatnonzero(h+res>=max(np.max(h-res),max(scores))-1e-5)
            extra=cand[~np.isin(cand,seed,assume_unique=True)]
            if len(extra):
                e=D[extra]@x
                if max(e)>max(scores): best=int(extra[e.argmax()])
            diff+=int(best>=10000)
        print('Q4 returned later duplicate ID',diff,'of',len(Q))
