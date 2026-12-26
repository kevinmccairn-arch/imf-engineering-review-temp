"""Run with NumPy and a local Exetasis-Peira checkout as argv[1]."""
import hashlib,json,subprocess,sys
import numpy as np

rev='6078c6ef5f55089bac02c28aa7d3c9c70a97813b'
base='runs_v3/research_round44/'
def git(*args):
    return subprocess.check_output(['git','-C',sys.argv[1],*args])
def get(path):
    return git('show',rev+':'+path)
raw=get(base+'results.json')
j=json.loads(raw)
assert git('rev-parse',rev+'^').decode().strip()==j['commit']=='6b510d37ee06eeca0172cf4dfe5a84160b18b012'
digest=hashlib.sha256(raw).hexdigest()
assert digest==get(base+'MANIFEST.sha256').decode().split()[0]=='5f933511e027d6bfb8ccafe3074e1b47eb27cf6a0e6412f8cbbe66f407919eb5'
assert hashlib.sha256(get('research_round44.py')).hexdigest()==j['script_sha256']
print('Verified parent, artifact, manifest and script',j['commit'],digest,j['script_sha256'])
def check(a,b):
    np.testing.assert_allclose(a,b,atol=1e-10,rtol=1e-10)
def count(x):
    check(x,round(x))
    return round(x)
q=j['Q1_reversible_forgetting']
pre=q['pre_erasure_active_old_q0_mse']
print('Pre-erasure MSE',pre)
for key,m in q['horizons'].items():
    a,r,p,z=[m[k] for k in ('active_old_q0','restored_old_q0','probe_old_q0','baseline_zero_q0')]
    check([r-a,p-z],[m['restored_minus_active']['mean_diff'],m['probe_minus_zero_baseline']['mean_diff']])
    print(key,'active/restored/probe',a,r,p,'restoration vs active %',100*(1-r/a),'probe vs zero %',100*(1-p/z))
e=j['Q2_evidence_integrity']
n=e['2C_counterfactual_n']
assert n==209==e['2B_gold_doc_n']+e['2B_alt_doc_n']
correct=[count(e['2B_'+k+'_n']*e['2B_'+k+'_bin_acc']) for k in ('gold_doc','alt_doc')]
print('Hybrid binary correct (paired, other)',correct,sum(correct),'of',n)
neutral=count(n*e['2C_3way_to_neutral_rate'])
same=count(n*e['2C_3way_unchanged_rate'])
print('Replacement neutral',neutral,'unchanged',same,'possible transitions to neutral',max(0,neutral-same),min(n-same,neutral))
q5=j['Q5_reranking_and_funnel']
assert sum(q5['5B_failure_funnel'].values())==n
for k,m in q5['rerankers'].items():
    print(k,'hits at 1/5/10',*[count(n*m['R@'+str(h)]) for h in (1,5,10)])
rows=j['Q4_checkpoint_efficiency']['rows']
assert len(rows)==12
for r in rows:
    check(r['total_ms'],r['rev_ms']+r['fwd_ms'])
    assert r['solver_non_conv']==0
fixed={(r['regime'],r['K']):r for r in rows if r['mode']=='fixed'}
for r in rows:
    if r['mode']=='adaptive':
        f=fixed[r['regime'],r['K']]
        print(r['regime'],r['K'],'adaptive/fixed forward %.3f total %.3f'%(r['fwd_ms']/f['fwd_ms'],r['total_ms']/f['total_ms']))
def rot(i,a):
    m=np.eye(8)
    m[np.ix_([i,i+4],[i,i+4])]=[[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]
    return m
def proj(x):
    return x@x.swapaxes(-1,-2)
def ci(x):
    lo,hi=np.percentile(np.random.default_rng(44).choice(x,(10000,len(x))).mean(1),[2.5,97.5])
    print('paired mean %.8f 95%% CI [%.8f, %.8f]'%(x.mean(),lo,hi))

# Reconstruct paired streams in source RNG order, then run seven policies in batches.
seeds=80
rngs=[np.random.default_rng(44300+k) for k in range(seeds)]
b=np.linalg.qr(np.stack([g.normal(size=(8,8)) for g in rngs]))[0][:,:,:4]
p0,p1=proj(b),proj(rot(0,1.3)@rot(1,1.)@b)
shift=np.array([g.integers(220,320) for g in rngs])
ns=np.full((seeds,600),.35)
for i,g in enumerate(rngs):
    for _ in range(5):
        start=g.integers(40,shift[i]-20) if g.random()<.6 else g.integers(shift[i]+80,580)
        width=g.integers(1,9)
        ns[i,start:start+width]=g.uniform(3.,12.)
noise=np.stack([g.normal(size=(600,24,8)) for g in rngs])
names=['fixed_0.85','v2_no_delay','v3_delay_only','v4_hyst_fixed','v5_auto_hyst','delay4','hyst3']
c=np.zeros((9,seeds,8,8))
counter=np.zeros(seeds)
run=np.zeros(seeds)
thr=np.full(seeds,3.)
fast=np.zeros((3,seeds),bool)
scores=[]
low=[]
for t in range(600):
    p=np.where((t<shift)[:,None,None],p0,p1)
    x=np.linalg.cholesky(2*p+ns[:,t,None,None]*np.eye(8))@noise[:,t].transpose(0,2,1)
    sample=proj(x)/24
    g=np.array([.65,.92])[:,None,None,None]
    c[:2]=g*c[:2]+(1-g)*sample
    f,s=proj(np.linalg.eigh(c[:2])[1][...,-4:])
    gap=np.linalg.norm(f-s,axis=(1,2))
    high=gap>.25
    counter=np.clip(counter+np.where(high,1,-1),0,12)
    thr=np.where(~high & (run>=1) & (run<=6),np.minimum(6,.85*thr+.15*(run+1)),thr)
    run=np.where(high,run+1,0)
    fast=np.where(fast,gap>=.18,np.stack([counter>=4,counter>=thr,counter>=3]))
    v2=np.clip(.95-.85*np.maximum(0,gap-.14),.68,.96)
    gamma=np.stack([np.full(seeds,.85),v2,*[np.where(flag,v2,.95) for flag in [counter>=3,fast[0],fast[1],counter>=4,fast[2]]]])
    low.append(gamma<.8)
    g=gamma[:,:,None,None]
    c[2:]=g*c[2:]+(1-g)*sample
    scores.append((proj(np.linalg.eigh(c[2:])[1][...,-4:])*p).sum((2,3))/4)
scores=np.array(scores)
low=np.array(low)
dt=np.arange(600)[:,None,None]-shift
stat=(dt<0)|(dt>=80)
steps=(low&stat).sum(0)
events=(low & ~np.concatenate([np.zeros_like(low[:1]),low[:-1]]) & stat).sum(0)
overall=scores[30:].mean(0)
ok=(scores>=.98)&(dt>=0)
def recovery(mask):
    return np.where(mask.any(0),mask.argmax(0)-shift,200)
rt=recovery(ok)
stable=recovery(np.lib.stride_tricks.sliding_window_view(ok,5,axis=0).all(-1))
for i,key in enumerate(names):
    vals=[a[i].mean() for a in (overall,events,steps,rt)]
    if i<5:
        ref=j['Q3_autonomous_hysteresis']['summary'][key]
        check(vals,[ref[k] for k in ('ov','events','steps','rec')])
    print(key,'overlap/events/steps/first recovery/5-step recovery',*[round(float(x),6) for x in vals+[stable[i].mean()]])
for x,y in [(3,0),(3,4),(3,2),(3,5),(6,2),(5,2),(3,6)]:
    print(names[x],'-',names[y],end=' ')
    ci(overall[x]-overall[y])
