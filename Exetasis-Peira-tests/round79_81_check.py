"""python round79_81_check.py PATH_TO_EXETASIS_CHECKOUT (NumPy required)."""
from pathlib import Path
import contextlib, hashlib, io, json, math, subprocess, sys, time
from typing import Optional, Set, Any, Dict, List, Tuple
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


parent="6065f702f49d6a595dd4e7af4fa95bed093cdef3"
pins=[
("9f222997d8b024cd6b0efe36bd3d52d8dc955e6a","8c4a7e18bddc81ff1d685e1674fbbaae9053a63acc96f1ad00d5b2844c45dc50","c01416a552d19b11312018b6216b2bdd228b549232676f8aec0957155eee9dcd"),
("05c26fd2a2c3ea8b16bd1bf726e53766bef9e449","33bddf265ee5804fe6b030e7bbf56fa9dc4a5f3523f7472de5029dc20f2131cc","27d8fc789bbee42ac2cebe0144264e8c0e47135a93379547cedb2122ef134d2e"),
("c496fd296a2c491aa5e0c9146482d4141058fa57","72323485e9cf5795a7cbaf7dd9338f8f777eba933cbd773e2478f8caf3ba7e8c","a20a4e6e094b0a4bc4dfaadb294691ad41c6c19d0e60b6403b16368c8357a80b")]
import types,unittest,warnings
def metrics(a):
    if isinstance(a,list): return [metrics(x) for x in a]
    return {k:metrics(v) for k,v in a.items() if "us_per_step" not in k} if isinstance(a,dict) else a

for n,(rev,digest,codehash) in enumerate(pins,79):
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
    src=src[src.index("def _run_rf_pair" if n==81 else "def _paired_boot_ci"):src.index("def main(")]
    if n==79:
        module=get("manifold_v1.py")
        if hashlib.sha256(module).hexdigest()!=j["module_sha256"] or j["module_sha256"]!="7ade62aae9a0f158f0b9d24e24a9704aa1b87b95a2535c24cdb2c424bf011c3b": raise ValueError("module")
        m=types.ModuleType("manifold_v1")
        sys.modules[m.__name__]=m
        exec(module,m.__dict__)
        tests=types.ModuleType("test_manifold_v1")
        exec(get("test_manifold_v1.py"),tests.__dict__)
        result=unittest.TextTestRunner(stream=sys.stdout,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(tests))
        assert result.wasSuccessful()
        from manifold_v1 import AdaptiveManifoldOperator, RollingIndexMigrator, TokenBucketAuditor, _norm_rows, _rls_update_f32, _subspace_iter_svd
    assert module==get("manifold_v1.py")
    functions={79:["run_q1_paired_loss_confirmation","run_q2_dimension_aware_promotion","run_q4_connected_memory_protection"],80:["run_q1_decoy_guard","run_q2_rangefinder_warmstart","run_q4_quarantine_buffer"],81:["run_q1_rf_stress","run_q2_quarantine_stress","run_q3_rx_corr"]}[n]
    for fn in functions:
        key,=[k for k in j if k.startswith(fn.split("_")[1].upper()+"_")]
        a=run(src,fn)
        try:
            check(metrics(a),metrics(j[key]))
            print(fn,"matched excluding timing")
        except AssertionError as exc:
            print(fn,"mismatch",exc)
            raise
print("GPU retrieval reviewed from artifacts only")
# Sensitivity tests. Change one generator parameter, retaining R81 seeds.
def namespace(source):
    env=dict(globals())
    exec(source,env)
    return env

env81=namespace(src)
print("Strict quarantine, 20 seeds, b=.25, fixed bias scale / harmful count / final squared L2")
for scale in [0.7,0.35,0.2,0.1]:
    variant=edit(src,"fixed_biases = {f: 0.70 *",f"fixed_biases = {{f: {scale} *")
    row=namespace(variant)["_eval_quarantine_regime"]("colluding_poison",0.25,True)
    print(scale,round(row["harmful_writes"],3),round(row["eval_mse"],6))
print("Legitimate shift, strict",env81["_eval_quarantine_regime"]("legit_abrupt_updates",0.25,True))

print("Stationary rank 8, d=128, 20 paired seeds, sigma / mean refreshes / last40 off / on / latent off / on")
# Record the prediction against the noiseless target as well as the observed target.
tracked=edit(src,"errs[t] = float(np.linalg.norm(y))","pred[t] = 0; errs[t] = float(np.linalg.norm(y))")
tracked=edit(tracked,"y_hat = U0 @ z_hat","y_hat = U0 @ z_hat; pred[t] = y_hat")
rf=namespace(tracked)
for sigma in [0.01,0.08,0.15,0.25]:
    rows=[]
    for seed in range(82000,82020):
        rng=np.random.default_rng(seed)
        d=128
        u,v=[np.linalg.qr(rng.normal(size=(d,8)))[0].astype(np.float32) for _ in range(2)]
        x=_norm_rows(rng.normal(size=(512,d)).astype(np.float32))
        target=x@(u@v.T).T
        y=target+sigma*rng.normal(size=x.shape).astype(np.float32)/math.sqrt(d)
        obs=[]; latent=[]
        for refresh in [False,True]:
            rf["pred"]=np.full_like(y,np.nan)
            errors,count=rf["_run_rf_pair"](x,y,auto_refresh=refresh)
            assert np.isfinite(rf["pred"]).all()
            obs.append(errors[-40:].mean())
            latent.append(np.linalg.norm((target-rf["pred"])[-40:],axis=1).mean())
        rows.append([count,*obs,*latent])
    print(sigma,*np.mean(rows,axis=0).round(5))

d,r=384,16
print("FP32 live array lower bound at warm start, excluding SVD scratch and small arrays")
print("Factors",8*d*r,"plus X/Y buffers",16*d*r,"plus Vt_y",8*d*r,"total",32*d*r)
