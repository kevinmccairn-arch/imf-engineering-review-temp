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
    parent="c7c521d70bfb246c370450c914f295b4396238db"
    items=[("137","1cc2a2674fcc3a870071f7bb4db655ca3118e7f2","fcc64a2d50f4e7ee04ecf159a6aca62442bb55aff2477e3a3f6c28151dedf7d1"),
           ("137_part2","1276e749a9ac3407ef4504f713f8f54088d0b29f","98e3dba146485606e338ddb9fc9cc28a63e110721dc843d67499925a887f9458")]
    hashes=["8d54900bc5d8ca7f0c084945637eab7435eb568223b5caeba78ebc480529a3b0","0c3bfdd7942c9098a64738d6f562832e5feeb525388002b1a2fdf3cecba3ed26"]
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
            assert digest(get('round137_worker.py'))=='e1115e56ca09668788c46a8d8ec03916dd3cac166212966d05abbefc94b2e0da'
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['research_round126','round137_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import research_round137 as r
        import inspect
        def measure(D,Dh,Q,err_r,label):
            metrics=[]
            for q in np.array_split(Q,40):
                exact=q@D.T
                approx=q@Dh.T
                for x,e,h in zip(q,exact,approx):
                    w=int(e.argmax())
                    ids=np.argpartition(-h,63)[:64]
                    short=ids[np.argsort(-h[ids])[:16]]
                    upper=h+err_r
                    base=(upper>=np.max(h-err_r))
                    # Only original rows indexed by short used to compute the incumbent.
                    cand=np.flatnonzero(upper>=np.max(D[short]@x))
                    assert len(cand)>0
                    best=cand[np.argmax(D[cand]@x)]
                    metrics.append([w not in short,w not in ids,not base[w],base.sum(),w not in cand,len(np.union1d(short,cand)),best!=w])
            a=np.array(metrics)
            print(label,'queries',len(a),'miss16/64/base',a[:,:3].sum(0),'base mean',a[:,3].mean(),'incumbent exclusions',a[:,4].sum(),'total unique candidates mean/p95',a[:,5].mean(),np.percentile(a[:,5],95),'rerank disagreements',a[:,6].sum())
        r.measure=measure
        code=inspect.getsource(r.run_5_exact_error_bound_adaptive_shortlist)
        exec(code.split('        exact_win =')[0]+"        measure(D,Dh,Q,err_r,label)\n",vars(r))
        r.run_5_exact_error_bound_adaptive_shortlist()
