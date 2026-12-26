"""Python 3 + NumPy. Supply a local Exetasis-Peira Git checkout as argv[1]."""
import hashlib, json, subprocess, sys
import numpy as np

rev = '6b5cd73314e95d9e630b4073b0184faf5da9b57a'
base = 'runs_v3/research_round39/'

def git(*args):
    return subprocess.check_output(['git','-C',sys.argv[1],*args])

def get(path):
    return git('show', rev+':'+path)

raw = get(base+'results.json')
j = json.loads(raw)
assert git('rev-parse',rev+'^').decode().strip() == j['commit'] == '1718bd3d210898b437f3fb9437a0a2176cd13d31'
digest = hashlib.sha256(raw).hexdigest()
assert digest == get(base+'MANIFEST.sha256').decode().split()[0] == '25d3358a7b89d38fc0d4c488b931108caaecccd1865bb06c655acba67d5f6580'
assert hashlib.sha256(get('research_round39.py')).hexdigest() == j['script_sha256']
print('Verified parent, manifest, results and script',j['commit'],digest,j['script_sha256'])

q = j['Q1_causal_decimation_65k']
for key,ref in q['summary'].items():
    rows = [m['budgets'][key] for m in q['models']]
    assert len(rows)==5 and q['horizon']==65536
    for r in rows:
        assert r['K_eff']==r['causal']['n_ckpts']==r['fixed_matched_K']['n_ckpts']==int(key[2:])
    f,c = [np.array([r[m]['actual_max_seg_err'] for r in rows]) for m in ('fixed_matched_K','causal')]
    vals = [np.median(f),np.median(c),np.median(f/c),sum(c<f)]
    np.testing.assert_allclose(vals,[ref[k] for k in ('fixed_med_max_err','causal_med_max_err','median_per_model_gain','causal_wins_out_of_5')],rtol=1e-11,atol=0)
    print(key,'fixed median %.8g causal median %.8g median gain %.9g wins %d'%tuple(vals))
    print('individual gains', [float(x) for x in f/c])
    print('last cuts',[r['causal_ck_last5'][-1] for r in rows])

r = j['Q2_extraction_aligned_scifact_100']
assert sum(r['exact_verdicts'].values())==r['ext_exact_sv_parsed']
assert sum(r['aligned_verdicts'].values())==r['ext_entity_aligned_count']
print('pairs, bare, extracted, aligned',r['n_pairs'],r['bare_sv_parsed'],r['exact_verdicts'],r['aligned_verdicts'])

# Independent batched simulation with the source experiment's RNG order.
def projector(c):
    u = np.linalg.eigh(c)[1][:,:,-4:]
    return u @ u.transpose(0,2,1)

def rotation(i,angle):
    a=np.eye(8)
    a[np.ix_([i,i+4],[i,i+4])]=[[np.cos(angle),-np.sin(angle)],[np.sin(angle),np.cos(angle)]]
    return a

def bootstrap(delta,seed,ref):
    samples=np.random.default_rng(seed).choice(delta,(10000,len(delta))).mean(1)
    vals=[delta.mean(),*np.percentile(samples,[2.5,97.5])]
    np.testing.assert_allclose(vals,[ref[k] for k in ('mean_diff','ci95_lo','ci95_hi')],rtol=0,atol=1e-10)
    print('difference %.9f CI [%.9f, %.9f]'%tuple(vals))

u=j['Q3_unified_v2_paired_cis']
all_d=[]
for i,name in enumerate(['stationary_noise','gradual_rot','abrupt_shift','periodic_rot','reversing_rot']):
    rngs=[np.random.default_rng(39300+1000*i+k) for k in range(80)]
    basis=np.linalg.qr(np.stack([g.normal(size=(8,8)) for g in rngs]))[0][:,:,:4]
    noise=np.stack([g.normal(size=(300,24,8)) for g in rngs])
    fast,slow,fixed,adaptive=np.zeros((4,80,8,8))
    scores=[]
    for t in range(300):
        rot=[np.eye(8),rotation(0,.015*t),np.eye(8) if t<150 else rotation(0,1.2)@rotation(1,1),rotation(0,.7*np.sin(2*np.pi*t/60)),rotation(0,.018*min(t,300-t))][i]
        b=rot@basis
        p=b@b.transpose(0,2,1)
        x=noise[:,t]@np.linalg.cholesky(2*p+.35*np.eye(8)).transpose(0,2,1)
        cov=x.transpose(0,2,1)@x/24
        fast=.65*fast+.35*cov
        slow=.92*slow+.08*cov
        fixed=.85*fixed+.15*cov
        gap=np.linalg.norm(projector(fast)-projector(slow),axis=(1,2))
        gamma=np.clip(.95-.85*np.maximum(gap-.14,0),.68,.96)[:,None,None]
        adaptive=gamma*adaptive+(1-gamma)*cov
        if t>=40:
            scores.append([(projector(c)*p).sum((1,2))/4 for c in (fixed,adaptive)])
    a,b=np.mean(scores,axis=0)
    ref=u['per_regime'][name]
    np.testing.assert_allclose([a.mean(),b.mean()],[ref['fixed_0.85'],ref['unified_v2']],atol=1e-10,rtol=0)
    print(name,end=' ')
    bootstrap(b-a,1,ref['uni_minus_fix'])
    all_d.extend(b-a)
print('Pooled',end=' ')
bootstrap(np.array(all_d),2,u['overall_uni_minus_fix'])
