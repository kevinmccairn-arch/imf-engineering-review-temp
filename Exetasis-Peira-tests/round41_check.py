"""Run with Python 3, NumPy and a local Exetasis-Peira checkout as argv[1]."""
import hashlib, json, subprocess, sys
import numpy as np

rev='82e7e10ac9040b1fb7c2d09fdef7a4a4ac6beeda'
base='runs_v3/research_round41/'
def git(*args):
    return subprocess.check_output(['git','-C',sys.argv[1],*args])
def get(path):
    return git('show',rev+':'+path)
raw=get(base+'results.json')
j=json.loads(raw)
assert git('rev-parse',rev+'^').decode().strip()==j['commit']=='6b5cd73314e95d9e630b4073b0184faf5da9b57a'
digest=hashlib.sha256(raw).hexdigest()
assert digest==get(base+'MANIFEST.sha256').decode().split()[0]=='2f3d323197578ac53bf6c6fe3b25659c3ba17d08d912f4696ff0070a930c2518'
assert hashlib.sha256(get('research_round41.py')).hexdigest()==j['script_sha256']
print('Verified parent, results, manifest and script',j['commit'],digest,j['script_sha256'])
def check(a,b):
    np.testing.assert_allclose(a,b,atol=1e-10,rtol=1e-11)
for row in j['Q2_actual_streaming_memory_savings']['dimensions']:
    d=row['d']
    full=(row['H']+1)*8*d
    assert full==row['full_history_payload_bytes']
    for k,v in row['causal_streaming'].items():
        payload=int(k[2:])*8*d
        assert payload==v['ckpt_payload_bytes']
        peak=row['full_history_peak_traced_bytes']/v['streaming_peak_traced_bytes']
        check([full/payload,peak],[v['payload_compression_ratio'],v['peak_memory_reduction_ratio']])
        print('Recorded Q2 d',d,k,'payload and traced peak ratios',full/payload,peak)

def ci(x,seed,ref=None):
    vals=np.random.default_rng(seed).choice(x,(10000,len(x))).mean(1)
    out=[x.mean(),*np.percentile(vals,[2.5,97.5])]
    if ref:
        check(out,[ref[k] for k in ('mean_diff','ci95_lo','ci95_hi')])
    return '%.8f [%.8f, %.8f]'%tuple(out)

def proj(x):
    return x@x.swapaxes(-2,-1)
def estimate(c):
    return proj(np.linalg.eigh(c)[1][...,-4:])
def basis(rngs):
    return np.linalg.qr(np.stack([r.normal(size=(8,8)) for r in rngs]))[0][:,:,:4]

print('Q3 ratio, overlap, illustrative error minus flat, chance-centred error (same slope)')
for i,r in enumerate(j['Q3_pure_eigengap_causality']['levels']):
    rngs=[np.random.default_rng(41300+i*100+n) for n in range(40)]
    b=basis(rngs)
    ratio=r['eig_ratio']
    cov=4/(1+ratio)*(np.eye(8)+(ratio-1)*proj(b))
    x=np.linalg.cholesky(cov)@np.stack([g.normal(size=(40,8)).T for g in rngs])
    eig,vec=np.linalg.eigh(proj(x)/40)
    ov=np.square(b.transpose(0,2,1)@vec[:,:,-4:]).sum((1,2))/4
    loss=.40-.35*ov
    check([1-1/ratio,((eig[:,4]-eig[:,3])/eig[:,-1]).mean(),loss.mean()],[r['true_eigengap'],r['empirical_eigengap'],r['subspace_err']])
    print(ratio,round(ov.mean(),6),ci(loss-.25,i,r['subspace_minus_flat']),ci(loss-.225,i))

def rotate(i,a):
    m=np.eye(8)
    m[np.ix_([i,i+4],[i,i+4])]=[[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]
    return m

u=j['Q4_continuous_switching_environment']
rngs=[np.random.default_rng(41400+k) for k in range(60)]
start=basis(rngs)
shift=rotate(0,1.3)@rotate(1,1.)@start
noise=np.stack([g.normal(size=(1000,24,8)) for g in rngs])
gs=[.50,.70,.85,.92,.97]
names=['fixed_%.2f'%g for g in gs]+['unified_v2']
phases=['stat1','abrupt','periodic','reversing','stat2']
c=np.zeros((8,60,8,8))
scores=[]
for t in range(1000):
    b=start if t<200 else shift
    if 400<=t<600:
        b=rotate(0,.7*np.sin(2*np.pi*(t-400)/50))@shift
    if 600<=t<800:
        b=rotate(0,.018*min(t-600,800-t))@shift
    p=proj(b)
    batch=np.linalg.cholesky(2*p+.35*np.eye(8))@noise[:,t].transpose(0,2,1)
    cov=proj(batch)/24
    gamma=np.array(gs+[.65,.92])[:,None,None,None]
    c[:7]=gamma*c[:7]+(1-gamma)*cov
    est=estimate(c[:7])
    gap=np.linalg.norm(est[5]-est[6],axis=(1,2))
    g=np.clip(.95-.85*np.maximum(gap-.14,0),.68,.96)[:,None,None]
    c[7]=g*c[7]+(1-g)*cov
    est[5]=estimate(c[7])
    scores.append((est[:6]*p).sum((2,3))/4)
scores=np.array(scores)
avg=scores[20:].mean(0)
for i,name in enumerate(names):
    check(avg[i].mean(),u['summary'][name]['overall'])
    for k,phase in enumerate(phases):
        check(scores[max(20,200*k):200*k+200,i].mean(),u['summary'][name]['phases'][phase])
best=avg[:-1].mean(1).argmax()
assert names[best]==u['best_fixed']
print('Q4 unified minus',names[best],ci(avg[-1]-avg[best],41,u['uni_minus_best_fixed']),'wins',int(sum(avg[-1]>avg[best])),'of 60')
for k,phase in enumerate(phases):
    a=scores[max(20,200*k):200*k+200].mean(0)
    print(phase,'paired difference vs overall best fixed',ci(a[-1]-a[best],42+k))
