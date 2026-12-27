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
    parent="65f3b63edb461d97e1c619bb441987572d0770ce"
    first="7567beb20f2bf7c2a1c1327c3c69a619f8064ac7"
    last="5b25de4a24ae85a987538ca71e11e7665cba8fe8"
    sh="18d8bdb6fdf60e28b967a56be2e4a899a347a9892c3647cf31606fd38b4b420d"
    wh="25cfe863c32e8159bd5f2916e2377eec11b3a3cc80149da6919d83783853dc02"
    items=[("140",first,parent,sh,"1487314884da10b749c8fdc48b90daaf8963ab79ae422844ffe989575380f099","731e38db4c252089efcb3b447988981814ab67068378ddeffc5c13e57cdcff63"),
           ("140",last,first,sh,wh,"918200e015957500fb0409ed08688e5756f9a2687b79a7d55ac76971739380ed"),
           ("140_part2",last,first,"b596f99491deb73bb0024e2f2d4e62c06884dc769804091d400bc24a068326e2",wh,"ae28644170bcd65b92a1e683a7e9b46c728dcb3ac6b23aae8a5431fdd144d6e3")]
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
            assert digest(get('round140_worker.py'))==worker_hash==j['worker_sha256']
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round134_worker','round135_worker','round136_worker','research_round126','round140_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        import research_round140_part2 as p
        from research_round126 import _pack_int4,_unpack_int4
        from manifold_v1 import _norm_rows
        print('artifact Q6',j['item_6_lut_tile_sweep']['max_unpack_diff'],j['item_6_lut_tile_sweep']['ok'])
        rng=np.random.default_rng(140600)
        sample=_norm_rows(rng.normal(size=(100000,384))).astype(np.float32)[:1000]
        for z in (8,7):
            pk,sc=_pack_int4(sample)
            a=p._unpack_int4_lut(pk,sc,np.arange(16,dtype=np.float32)-z)
            print('Q6 zero point',z,'max abs diff',np.max(np.abs(a-_unpack_int4(pk,sc))))
        def compare(D,Q):
            pk,sc=_pack_int4(D)
            exact=D.astype(float)
            base=_norm_rows(_unpack_int4(pk,sc)).astype(np.float32).astype(float)
            r=np.nextafter(np.linalg.norm(exact-base,axis=1).astype(np.float32),np.float32(np.inf)).astype(float)
            nx=np.linalg.norm(exact,axis=1)
            nh=np.linalg.norm(base,axis=1)
            eps=2.**-24
            gamma=D.shape[1]*eps/(1-D.shape[1]*eps)
            winners=(Q.astype(float)@exact.T).argmax(1)
            for z in (8,7):
                lut=np.arange(16,dtype=np.float32)-z
                h=np.empty((len(Q),len(D)))
                for i in range(0,len(D),8192):
                    block=slice(i,i+8192)
                    dt=_norm_rows(p._unpack_int4_lut(pk[block],sc[block],lut))
                    for j0,q in enumerate(Q): h[j0,block]=dt@q
                counts=[]
                for q,v,w in zip(Q,h,winners):
                    nq=np.linalg.norm(q.astype(float))
                    rad=nq*r+gamma*nq*(nx+nh)+4*eps*np.abs(v)
                    ids=np.argpartition(-v,15)[:16]
                    best=float(np.max(D[ids]@q))
                    cut=max((v-rad).max(),best)-gamma*nq*nx[ids].max()-4*eps*abs(best)
                    cand=np.flatnonzero(v+rad>=cut)
                    counts.append((len(cand),w not in cand))
                    if len(Q)==1: print('truth',w,'upper',v[w]+rad[w],'cut',cut,'returned',cand[np.argmax(exact[cand]@q)] if len(cand) else None)
                print('zero point',z,'queries',len(Q),'mean candidates',np.mean(counts,axis=0)[0],'winner exclusions',sum(c[1] for c in counts))
        # Row 0 matches the query. Other rows have uniform coordinates.
        D=np.ones((32,384))
        D[0,0]=7
        D=_norm_rows(D).astype(np.float32)
        compare(D,D[:1])
        rng=np.random.default_rng(140500)
        centers=_norm_rows(rng.normal(size=(1000,384))).astype(np.float32)
        D=_norm_rows(centers[np.arange(100000)%1000]+.01*rng.normal(size=(100000,384))).astype(np.float32)
        Q=_norm_rows(D[:50]+.02*rng.normal(size=(50,384))).astype(np.float32)
        compare(D,Q)
