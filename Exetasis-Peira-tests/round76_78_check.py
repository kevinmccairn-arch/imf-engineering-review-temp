"""python round76_78_check.py PATH_TO_EXETASIS_CHECKOUT (NumPy required)."""
from pathlib import Path
import contextlib, hashlib, io, json, math, subprocess, sys, time
from typing import Any, Dict, List, Tuple
import numpy as np

def git(*args):
    return subprocess.check_output(["git","-C",sys.argv[1],*args])

def run(code, name):
    env = dict(globals())
    exec(code, env)
    with contextlib.redirect_stdout(io.StringIO()):
        return env[name]()
def check(a,b):
    if isinstance(b, dict):
        assert a.keys()==b.keys()
        for k in b:
            check(a[k],b[k])
    elif isinstance(b,list):
        assert len(a)==len(b)
        for x,y in zip(a,b):
            check(x,y)
    elif isinstance(b,float):
        np.testing.assert_allclose(a,b,atol=1e-6,rtol=1e-5)
    else:
        assert a==b


def edit(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)


parent="3e6e2b903437d13938432f4cee4a09b2d5652e54"
pins=[
("15a10321d55c0b95c4af94d71e4417dc1b5b9719","92c0c36a6ff031de7cf7ea08b9eca8ed5ae91ca55c53bdfc16d1c7f851b4c548","f7e4a31b63c3731cf86d83e7f8a65cf92ae7364108de9d2a55843799948fc262"),
("3d3a84d5bddba634e80fa83fdab2ddf78ea94ec4","88d42c1f7119bf3f91c13e65c2026848609fe941d8a5de140c9596b551da3b0f","a236337ca30caf0ed18ffcdedb16176af3fc55e1069b4eeee87a3b7e051d1324"),
("6065f702f49d6a595dd4e7af4fa95bed093cdef3","6d4a309e6f0a0313e50643070e4929a47dbc359c36918cdb2a88b981d1c4f85f","bd5774148ba89e206befa288c01667bccf42f47b3989e9bf839037391132e01c")]
import types,unittest,warnings
def metrics(a):
    if isinstance(a,list): return [metrics(x) for x in a]
    return {k:metrics(v) for k,v in a.items() if "us_per_step" not in k} if isinstance(a,dict) else a

for n,(rev,digest,codehash) in enumerate(pins,76):
    def get(path):
        return git("show",rev+":"+path)
    base=f"runs_v3/research_round{n}/"
    raw=get(base+"results.json")
    j=json.loads(raw)
    script=get(f"research_round{n}.py")
    assert git("rev-parse",rev+"^").decode().strip()==parent==j["commit"]
    assert hashlib.sha256(raw).hexdigest()==get(base+"MANIFEST.sha256").decode().split()[0]==digest
    if hashlib.sha256(script).hexdigest()!=codehash or codehash!=j["script_sha256"]: raise ValueError("source mismatch")
    print(n,"verified parent, script, result and manifest",digest)
    parent=rev
    src=script.decode()
    src=src[src.index("def _norm_rows" if n!=78 else "def _ret_metrics"):src.index("def main(")]
    if n==76: old=src
    if n==78:
        module=get("manifold_v1.py")
        if hashlib.sha256(module).hexdigest()!=j["module_sha256"] or j["module_sha256"]!="9fea2e0f74cad7d752861461d7a89473397c8b5c900e9317da63ffd67ce6a1ce": raise ValueError("module")
        m=types.ModuleType("manifold_v1")
        sys.modules[m.__name__]=m
        exec(module,m.__dict__)
        tests=types.ModuleType("test_manifold_v1")
        exec(get("test_manifold_v1.py"),tests.__dict__)
        result=unittest.TextTestRunner(stream=sys.stdout,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(tests))
        assert result.wasSuccessful()
        from manifold_v1 import ManifoldV1,_norm_rows
    functions={76:["run_q1_wait_tight_stress","run_q2_scale_invariant_readiness","run_q3_matrix_free_adam"],77:["run_q1_alternating_rls","run_q2_noise_adaptive_wait"],78:["run_e1_unified_operator","run_e2_unified_auditor"]}[n]
    for fn in functions:
        key,=[k for k in j if k.startswith(fn.split("_")[1].upper()+"_")]
        a=run(src,fn)
        check(metrics(a),metrics(j[key]))
        print(fn,"matched excluding timing")
print("Embedding experiments checked from artifacts only")

def gap(reset):
    op=m.AdaptiveManifoldOperator(np.zeros((4,4),np.float32))
    x=np.eye(4,dtype=np.float32)[0]
    op.cache=[(0.5*x[:,None],x[:,None])]
    for factor in [.5,0,0,0,0,0,.5]:
        op.step(x,factor*x)
        if reset and not op.waiting:
            op.pending_ci,op.pending_cnt=-1,0
    return op.hits
print("Separated matches, hits as shipped / clear pending on gap",gap(False),gap(True))
with warnings.catch_warnings():
    warnings.simplefilter("ignore",RuntimeWarning)
    X=_norm_rows(np.random.default_rng(42).normal(size=(32,8)).astype(np.float32))
    mig=m.RollingIndexMigrator().fit(X,X)
    scores=mig.score_mixed(X[:1],X,mig.project_docs(X),np.arange(32)<16)
    print("Small pool, finite scores",np.isfinite(scores).sum(),"/",scores.size)
    auditor=m.TokenBucketAuditor()
    print("One-source score",auditor.observe(X[:1])[-1])
    print("Finite history",np.isfinite(auditor.hist).all())

for d in [64,128,256,384]:
    ready=[]
    for seed in range(5):
        op=m.AdaptiveManifoldOperator(np.zeros((d,d),np.float32))
        for x in _norm_rows(np.random.default_rng(79000+seed).normal(size=(180,d)).astype(np.float32)):
            y=x.copy()
            y[16:]=0
            op.step(x,y)
            if op.promotions_by_leverage+op.promotions_by_timeout: break
        assert op.promotions_by_leverage+op.promotions_by_timeout==1
        ready.append(op.promotions_by_leverage)
    print("rank 16, d",d,"first promotion by leverage",sum(ready),"/ 5")

start=old.index("def _run_q1_scenario")
env=dict(globals())
exec(old[start:old.index("    cur_U = ",start)]+"    return F0,X_all,Y_all,dwell\n",env)
print("R76 generator with R78 module, 20 paired seeds. Count streams with final segment switch / D0 switch, mean next15 L2")
for scenario in ["clean_return","noisy_return_0.08","noisy_return_0.15","partial_blend_50","decoy_shared_subspace","long_domains"]:
    for gate in [.12,.04]:
        switches=correct=0
        err=[]
        for seed in range(79000,79020):
            F,X,Y,L=env["_run_q1_scenario"](seed,scenario)
            op=m.AdaptiveManifoldOperator(F,wait_abs_norm=gate)
            first=None
            changed=d0=False
            for t,(x,y) in enumerate(zip(X,Y)):
                k=op.hits
                pred=op.predict(x)
                out,_=op.step(x,y)
                assert np.array_equal(pred,out)
                if first is None and op.promotions_by_leverage+op.promotions_by_timeout:
                    first=op.cur_U
                if t>=4*L and op.hits>k:
                    changed=True
                    d0 |= op.cur_U is first
                if 4*L<t<=4*L+15: err.append(float(np.linalg.norm(pred-y)))
            switches+=changed
            correct+=d0
        print(scenario,gate,switches,correct,round(float(np.mean(err)),5))
