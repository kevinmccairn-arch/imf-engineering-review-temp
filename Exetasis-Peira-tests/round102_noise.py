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

# Paired Q1 repro and anisotropic output noise. Equal total variance.
for anis in (False,True):
    code=edit(src,"    arms = (\"uncond_64\", \"uncond_32\", \"gain_no_margin\", \"gain_oracle_sigma\", \"gain_est_sigma\")", '    arms = ("uncond_32", "gain_est_sigma", "scalar_t", "directional")')
    code=edit(code,"            Y_all = X_all @ D_true.T + sigma * g.normal(size=(64, d)) / math.sqrt(d)","""            noise=g.normal(size=(64,d))
            if anis:
                noise[:,0]*=math.sqrt(.80*d)
                noise[:,1:]*=math.sqrt(.20*d/(d-1))
            Y_all = X_all @ D_true.T + sigma * noise / math.sqrt(d)""")
    code=edit(code,"steps.append((D_64, D_32, Xv_pinv, Yv, sigma_hat, truths, q_indep))","steps.append((D_64, D_32, Xv_pinv, Yv, sigma_hat, truths, q_indep, res_v))")
    code=edit(code,"truths, q_indep in steps:","truths, q_indep, res_v in steps:")
    code=edit(code,"                    if acc:\n                        mem[fid]", """                    if arm=="scalar_t":
                        _,_,acc=estimate_update_gain(m,delta,y_hat,se_y=se_y,z_margin=1.745884)
                    if arm=="directional":
                        norm=np.linalg.norm(delta)
                        se=h_norm*np.linalg.norm(res_v@(delta/max(norm,1e-20)))/np.sqrt(16)
                        _,_,acc=estimate_update_gain(m,delta,y_hat,se_y=se,z_margin=1.745884)
                    if acc:
                        totals[arm].append(old_d-new_d)
                        mem[fid]""")
    # Residual projection uses 32-16=16 degrees of freedom, one-sided t_16.
    env=execute(code)
    from collections import defaultdict
    env.update(anis=anis,totals=defaultdict(list))
    print("80 percent variance on first coordinate",anis)
    out=env["run_q1_update_gain_est_sigma"]()
    for arm,r in out.items():
        if not anis and arm in ("uncond_32","gain_est_sigma"):
            compare(r,j["Q1_update_gain_est_sigma"][arm])
        values=np.array(env["totals"][arm])
        print(arm,"harm sum",float(-values[values < -1e-12].sum()),"max",float(-values.min()))

# If a target is outside the verification row space, pseudoinverse
# prediction can be zero even though the stored vector is exactly correct.
from manifold_v2 import estimate_update_gain
X=np.eye(16)[:-1]
m=np.eye(16)[-1]
delta=-.3*m
h=m@np.linalg.pinv(X)
print("rank-deficient, target outside span",estimate_update_gain(m,delta,h@X,.05*np.linalg.norm(h)/4),"actual gain",-float(delta@delta))
