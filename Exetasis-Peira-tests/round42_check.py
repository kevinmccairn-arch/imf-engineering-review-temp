"""Run with NumPy and the local Exetasis-Peira checkout path as argv[1]."""
import hashlib,json,subprocess,sys
import numpy as np

rev='81f316d789118dcc452fa2d99a5b91866063356f'
base='runs_v3/research_round42/'
def git(*args):
    return subprocess.check_output(['git','-C',sys.argv[1],*args])
def get(path):
    return git('show',rev+':'+path)
raw=get(base+'results.json')
j=json.loads(raw)
assert git('rev-parse',rev+'^').decode().strip()==j['commit']=='9dab26a0ebb91852b7cc63d28afe95f4e410bec5'
digest=hashlib.sha256(raw).hexdigest()
assert digest==get(base+'MANIFEST.sha256').decode().split()[0]=='12f5c38d3b73f490babb60f7945811d15aa3be1d4c1d56c22794ef3c985862b1'
assert hashlib.sha256(get('research_round42.py')).hexdigest()==j['script_sha256']
print('Verified parent, artifact, manifest and script',j['commit'],digest,j['script_sha256'])
def check(a,b):
    np.testing.assert_allclose(a,b,atol=1e-10,rtol=1e-10)
q=j['Q1_entity_alignment_audit']
a=q['1A_sentence_selection']
n=a['n_claim_doc_pairs']
for key in ('rationale_hit_rate','extractable_rate'):
    x=np.array([a[f'top{k}_{key}'] for k in (1,3)])*n
    check(x,x.round())
    print(key,x.round().astype(int),'of',n,'gain',round(x[1]-x[0]))
b=q['1B_qualification_preservation']
assert sum(r['strict_sv']==r['gold'] for r in b['cases'])==b['strict_sv_ok']==6
assert sum(r['naive_stripped']=='supported' and r['gold']!='supported' for r in b['cases'])==b['naive_false_supports']==6
print('Qualification counts verified. Recorded resolver totals',q['1C_coref_abbrev_alias'])

for row in j['Q2_true_streaming_memory']['scaling']:
    h=row['H']
    mask=np.zeros(h,dtype=np.float64)
    width=max(128,h//64)
    starts=(h//8,h//2,3*h//4)
    for start in starts:
        mask[start:start+width]=1.
    # Equivalent constant-size schedule for forward and reverse traversal.
    assert all(mask[t]==any(start<=t<start+width for start in starts) for t in range(h))
    print('H',h,'untraced schedule KiB',mask.nbytes/1024,'interval replacement matches every step')
    for mode in ('adaptive','fixed'):
        r=row[mode]
        print(mode,'reported peak KiB',r['peak_traced_bytes']/1024,'endpoint error',r['z0_err'])

for r in j['Q3_erasure_vs_reversal_vs_rotation']['regimes']:
    for m in ('hedge','geo'):
        check(r[m]['overall'],(r[m]['chg']+r[m]['sta'])/2)
    for part in ('chg','sta','overall'):
        delta=r['geo'][part]-r['hedge'][part]
        ci=r['geo_minus_hedge_'+part]
        check(delta,ci['mean_diff'])
        print(r['kind'],part,'relative %.3f%%'%(100*delta/r['hedge'][part]),'reported CI',ci['ci95_lo'],ci['ci95_hi'])

def rot(i,a):
    m=np.eye(8)
    m[np.ix_([i,i+4],[i,i+4])]=[[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]
    return m
def proj(x):
    return x@x.swapaxes(-1,-2)
def ci(delta,seed,ref=None):
    lo,hi=np.percentile(np.random.default_rng(seed).choice(delta,(10000,len(delta))).mean(1),[2.5,97.5])
    if ref:
        check([delta.mean(),lo,hi],[ref[k] for k in ['mean_diff','ci95_lo','ci95_hi']])
    print('paired mean %.8f 95%% CI [%.8f, %.8f]'%(delta.mean(),lo,hi))

q=j['Q4_noise_spike_persistence']
rngs=[np.random.default_rng(42400+k) for k in range(60)]
b=np.linalg.qr(np.stack([g.normal(size=(8,8)) for g in rngs]))[0][:,:,:4]
p0,p1=proj(b),proj(rot(0,1.3)@rot(1,1.)@b)
noise=np.stack([g.normal(size=(600,24,8)) for g in rngs])
spikes={t+i for t in (60,110,160,460,530) for i in range(3)}
c=np.zeros((5,60,8,8))
counter=np.zeros(60)
scores=[]
low=[]
for t in range(600):
    p=p0 if t<200 else p1
    x=np.linalg.cholesky(2*p+(8 if t in spikes else .35)*np.eye(8))@noise[:,t].transpose(0,2,1)
    sample=proj(x)/24
    g=np.array([.65,.92,.85])[:,None,None,None]
    c[:3]=g*c[:3]+(1-g)*sample
    f,s=proj(np.linalg.eigh(c[:2])[1][...,-4:])
    gap=np.linalg.norm(f-s,axis=(1,2))
    counter=np.clip(counter+np.where(gap>.25,1,-1),0,10)
    v2=np.clip(.95-.85*np.maximum(0,gap-.14),.68,.96)
    gamma=np.stack([v2,np.where(counter>=3,v2,.95)])
    low.append(gamma<.8)
    g=gamma[:,:,None,None]
    c[3:]=g*c[3:]+(1-g)*sample
    scores.append((proj(np.linalg.eigh(c[2:])[1][...,-4:])*p).sum((2,3))/4)
scores=np.array(scores)
low=np.array(low)
stat=(np.arange(600)<200)|(np.arange(600)>=400)
steps=low[stat].sum(0)
events=(low & ~np.concatenate([np.zeros_like(low[:1]),low[:-1]]))[stat].sum(0)
overall=scores[30:].mean(0)
recovered=scores[200:]>=.98
assert recovered.any(0).all()
rt=recovered.argmax(0)
for i,key in enumerate(('fixed_0.85','unified_v2','unified_v3_persist')):
    ref=q['summary'][key]
    check([overall[i].mean(),scores[stat & (np.arange(600)>=30),i].mean(),scores[200:400,i].mean()],[ref['overall'],ref['stat_ov'],ref['shift_ov']])
    print(key,'overall',overall[i].mean(),'first recovery',rt[i].mean())
    if i:
        check([steps[i-1].mean(),rt[i].mean()],[ref['false_switches'],ref['rec_time']])
        print('stationary steps under 0.80',steps[i-1].mean(),'distinct entries under 0.80',events[i-1].mean())
for label,x,seed,ref in [('v3-v2 overlap',overall[2]-overall[1],42,'v3_minus_v2_overall'),('low steps',steps[1]-steps[0],43,'v3_minus_v2_false_switches'),('distinct entries',events[1]-events[0],44,None),('recovery delay',rt[2]-rt[1],45,None),('v3-fixed overlap',overall[2]-overall[0],46,None)]:
    print(label,end=' ')
    ci(x,seed,q.get(ref))
