"""Run with NumPy and a Git checkout of Exetasis-Peira as the first argument."""
import contextlib, hashlib, io, json, os, subprocess, sys, tempfile, types, unittest
from pathlib import Path
import numpy as np

def compare(a,b):
    if isinstance(b,dict):
        assert a.keys()==b.keys()
        for k in b:
            compare(a[k],b[k])
    elif isinstance(b,list):
        assert len(a)==len(b)
        for x,y in zip(a,b):
            compare(x,y)
    elif isinstance(b,float):
        np.testing.assert_allclose(a,b,rtol=1e-5,atol=1e-6)
    else:
        assert a==b,(a,b)

def git(*args):
    return subprocess.check_output(["git","-C",sys.argv[1],*args])

def get(path):
    return git("show",rev+":"+path)

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def execute(s):
    sys.modules["review"]=types.ModuleType("review")
    env=vars(sys.modules["review"])
    env["__file__"]=__file__
    exec(s,env)
    return env

parent="13aa344a80689128a681681c491add9acd527156"
rev="791e6bd4b1cb73d420664c0b66e1630173d0248f"
expected="af1e1b3aa1c26e40e1626a962cb216975c1db4a003f6e74ac1bf6ef6ef8a49a8"
n=102
base=f"runs_v3/research_round{n}/"
raw=get(base+"results.json")
j=json.loads(raw)
script=get(f"research_round{n}.py")
assert git("rev-parse",rev+"^").decode().strip()==j["commit"]==parent
parent=rev
assert digest(raw)==expected==get(base+"MANIFEST.sha256").decode().split()[0]
assert digest(script)==j["script_sha256"]
print(n,"verified parent, manifest, script and result")
for name in ["manifold_v1","manifold_v2"]:
    mod=types.ModuleType(name)
    sys.modules[name]=mod
    exec(get(name+".py"),mod.__dict__)

src=script.decode().split("def main(")[0]
def edit(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)
def ci(a):
    gen=np.random.default_rng(103001)
    return np.round(np.quantile(gen.choice(a,(10000,len(a))).mean(axis=1),[.025,.975]),6)
# Q2: reproduce first, then vary the fit without buying more rows.
code=edit(src,'arms = ("uncond_prev", "gain_est_sigma_prev")','arms = ("uncond_prev", "gain_est_sigma_prev","current40","current20","gain20")')
code=edit(code,"            D_prev = QA.copy()", """            D_prev = QA.copy()
            unrelated=[]
            losses=[]
            for_rank=[]
            qgen=np.random.default_rng(103700+i)""")
code=edit(code,"                upd_idx, upd_vecs = [], []","""                proposal=D_prev
                if arm=="current40":
                    proposal=M_v
                elif arm in ("current20","gain20"):
                    proposal=(np.linalg.pinv(Xv[:20])@Yv[:20]).T
                    Xv,Yv=Xv[20:],Yv[20:]
                    Xv_pinv=np.linalg.pinv(Xv)
                    sigma_hat=np.linalg.norm(Yv-Xv@Xv_pinv@Yv)/np.sqrt(len(Xv)-d)
                upd_idx, upd_vecs = [], []""")
code=edit(code,"prop = doc_X[fid] @ D_prev.T","prop = doc_X[fid] @ proposal.T")
code=edit(code,'if arm == "uncond_prev":','if arm in ("uncond_prev","current20","current40"):')
code=edit(code,"                D_prev = M_v", """                losses.append(np.mean(mses[-n_chg:]))
                for_rank.append(np.mean(ranks[-n_chg:]))
                qs=_norm_rows(Y0[n_chg:]+.25*qgen.normal(size=Y0[n_chg:].shape)/np.sqrt(d))
                _,ss=store.snapshot_and_score(qs.astype(np.float32),calibrated=False)
                unrelated.extend([1+np.sum(row>row[k+n_chg]) for k,row in enumerate(ss)])
                D_prev = M_v""")
code=edit(code,"                store.save_checkpoint(ckpt)","""                data.setdefault(arm,[]).append([np.mean(losses),np.mean(for_rank),np.mean(unrelated),np.mean(np.array(unrelated)==1)])
                store.save_checkpoint(ckpt)""")
scope=execute(code)
scope["data"]={}
rows=scope["run_q2_actual_index_retrieval"]()
stats=scope["data"]
for arm in rows:
    if arm in j["Q2_actual_index_retrieval"]:
        compare(rows[arm],j["Q2_actual_index_retrieval"][arm])
    print(arm,"changed MSE, rank, stable rank, stable R@1",np.mean(stats[arm],axis=0))
for a,b in [("gain_est_sigma_prev","uncond_prev"),("gain_est_sigma_prev","current40"),("gain20","current20")]:
    print(a,"minus",b,"95% intervals")
    for col in (np.array(stats[a])-np.array(stats[b])).T:
        print(ci(col))
