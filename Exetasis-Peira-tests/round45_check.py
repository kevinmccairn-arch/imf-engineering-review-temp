"""Run with NumPy and a local Exetasis-Peira checkout as argv[1]."""
import hashlib,json,subprocess,sys
import numpy as np

rev='9adfd169ec6a85e4daa5d6834e148dafa0edfdf9'
base='runs_v3/research_round45/'
def git(*args):
    return subprocess.check_output(['git','-C',sys.argv[1],*args])
def get(path):
    return git('show',rev+':'+path)
raw=get(base+'results.json')
j=json.loads(raw)
assert git('rev-parse',rev+'^').decode().strip()==j['commit']=='6078c6ef5f55089bac02c28aa7d3c9c70a97813b'
digest=hashlib.sha256(raw).hexdigest()
assert digest==get(base+'MANIFEST.sha256').decode().split()[0]=='cd648691a9407e803421c73f967823c45c103af976cdc97b349d7de8c55b1b43'
assert hashlib.sha256(get('research_round45.py')).hexdigest()==j['script_sha256']
print('Verified parent, artifact, manifest and script',j['commit'],digest,j['script_sha256'])
def check(a,b):
    np.testing.assert_allclose(a,b,atol=1e-10,rtol=1e-10)
def count(x):
    check(x,round(x))
    return round(x)

from collections import Counter
import math
for k,r in j['Q1_Q2_disjoint_dormant_vs_control']['horizons'].items():
    a,b=r['exp_probe'],r['ctrl_probe']
    check(a-b,r['exp_minus_ctrl_probe']['mean_diff'])
    print(k,'probe ratio %.4f reduction %.3f%% router reduction %.3f%%'%(b/a,100*(1-a/b),100*(1-r['exp_restored']/r['exp_active'])))
q=j['Q3_Q5_bm25_e2e_and_all_209_trails']
rows=q['all_209_trails']
n=len(rows)
assert n==209==len({(r['claim_id'],r['gold_doc_id']) for r in rows})
print('unique claims',len({r['claim_id'] for r in rows}))
for k,p in q['pipelines'].items():
    print(k,'doc hits, binary correct, decided, correct',*[count(n*p[x]) for x in ('R@1','e2e_bin_acc_all','e2e_3way_cov','e2e_3way_acc_all')])
for r in rows:
    assert r['is_gold_doc']==(r['gold_doc_id']==r['retrieved_doc_id'])
groups={}
for r in rows:
    groups.setdefault(r['claim_id'],[]).append(r)
for field in ['gold','retrieved_doc_id','orig_3way','orig_bin']:
    print(field,'inconsistent claims',sum(len({r[field] for r in group})>1 for group in groups.values()))
unique=[group[0] for group in groups.values()]
print('Unique claim verdicts if consistent',sorted(Counter((r['gold'],r['orig_3way']) for r in unique).items()))
print('Unique binary correct',sum(r['gold']==r['orig_bin'] for r in unique))
print('Correct three-way on nonpaired rows with another matching annotated doc',sum(not r['is_gold_doc'] and r['orig_3way']==r['gold'] and any(g['is_gold_doc'] for g in groups[r['claim_id']]) for r in rows))
for a,m in q['cf_3x3_transition_matrix'].items():
    for b,num in m.items():
        assert num==sum(r['orig_3way']==a and r['cf_3way']==b for r in rows)
    print(a,m)
for hit in [True,False,None]:
    sub=[r for r in rows if hit is None or r['is_gold_doc']==hit]
    dec=[r for r in sub if r['orig_3way']!='neutral']
    good=sum(r['orig_3way']==r['gold'] for r in dec)
    binary=sum(r['orig_bin']==r['gold'] for r in sub)
    print('paired document',hit,'n',len(sub),'binary correct',binary,'decided',len(dec),'correct',good)
p=q['pipelines']['lexical_bm25lite']
check([sum(r['is_gold_doc'] for r in rows)/n,binary/n,len(dec)/n,good/len(dec),good/n],[p[k] for k in ('R@1','e2e_bin_acc_all','e2e_3way_cov','e2e_3way_acc_dec','e2e_3way_acc_all')])
print('claim-level paired doc match',len({r['claim_id'] for r in rows if r['is_gold_doc']}))
print('gold to predicted',sorted(Counter((r['gold'],r['orig_3way']) for r in rows).items()))
def rot(i,a):
    m=np.eye(8)
    m[np.ix_([i,i+4],[i,i+4])]=[[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]
    return m
def proj(x):
    return x@x.swapaxes(-1,-2)

for scenario,q in j['Q4_delay4_vs_v4_hysteresis'].items():
    fresh=scenario=='fresh_rand_spikes'
    rngs=[np.random.default_rng((45400 if fresh else 46400)+i) for i in range(80)]
    b=np.linalg.qr(np.stack([g.normal(size=(8,8)) for g in rngs]))[0][:,:,:4]
    p0,p1=proj(b),proj(rot(0,1.3)@rot(1,1.)@b)
    ns=np.full((80,600),.35)
    for i,g in enumerate(rngs):
        for _ in range(6):
            start=g.integers(30,190) if g.random()<.6 else g.integers(410,580)
            width=g.integers(1,11)
            ns[i,start:start+width]=g.uniform(3,14)
    noise=np.stack([g.normal(size=(600,24,8)) for g in rngs])
    c=np.zeros((6,80,8,8))
    counter=np.zeros(80)
    fast=np.zeros(80,bool)
    scores=[]
    low=[]
    for t in range(600):
        switched=(t>=240) if fresh else (200<=t<280)
        p=p1 if switched else p0
        x=np.linalg.cholesky(2*p+ns[:,t,None,None]*np.eye(8))@noise[:,t].transpose(0,2,1)
        sample=proj(x)/24
        g=np.array([.65,.92])[:,None,None,None]
        c[:2]=g*c[:2]+(1-g)*sample
        f,s=proj(np.linalg.eigh(c[:2])[1][...,-4:])
        gap=np.linalg.norm(f-s,axis=(1,2))
        counter=np.clip(counter+np.where(gap>.25,1,-1),0,12)
        fast=np.where(fast,gap>=.18,counter>=4)
        scale=np.clip(.95-.85*np.maximum(0,gap-.14),.68,.96)
        gamma=np.stack([np.full(80,.85),*[np.where(flag,scale,.95) for flag in (counter>=3,counter>=4,fast)]])
        low.append(gamma<.8)
        g=gamma[:,:,None,None]
        c[2:]=g*c[2:]+(1-g)*sample
        scores.append((proj(np.linalg.eigh(c[2:])[1][...,-4:])*p).sum((2,3))/4)
    scores=np.array(scores)
    low=np.array(low)
    stat=(np.arange(600)<200)|(np.arange(600)>=400)
    steps=low[stat].sum(0)
    events=(low & ~np.concatenate([np.zeros_like(low[:1]),low[:-1]]))[stat].sum(0)
    overall=scores[30:].mean(0)
    ok=scores[240 if fresh else 280:]>=.98
    rt=np.where(ok.any(0),ok.argmax(0),200)
    print(scenario)
    for i,key in enumerate(['fixed_0.85','v3_delay3','v3_delay4','v4_hyst_fixed']):
        vals=[a[i].mean() for a in (overall,events,steps,rt)]
        check(vals,[q['summary'][key][k] for k in ('ov','events','steps','rec')])
        print(key,'overlap/events/steps/recovery',*[round(float(x),7) for x in vals])
    diff=overall[3]-overall[2]
    ci=np.percentile(np.random.default_rng(1).choice(diff,(10000,80)).mean(1),[2.5,97.5])
    check([diff.mean(),*ci],[q['v4_minus_delay4_ov'][k] for k in ('mean_diff','ci95_lo','ci95_hi')])
    print('V4-delay4 CI',ci,'delay4 wins,ties,losses',sum(diff<0),sum(diff==0),sum(diff>0))

# Diagnostic replay only. Save the reference trajectory for error scoring.
q=j['Q6_hard_instability_ckpt']
H=q['H']
rng=np.random.default_rng(45600)
R=rng.normal(size=(8,8))
A=(R-R.T)*.12
I=np.eye(8)
w=rng.normal(size=8)*.45
z=rng.normal(size=8)
z/=np.linalg.norm(z)
hist=[z]
def mats(t,x):
    wt=w*(12. if 3000<=t<3400 or 11500<=t<11900 else 1.)
    k=1/(1+math.exp(-max(-50.,min(50.,float(wt@x)))))
    return I-.125*k*A,I+.125*k*A
for t in range(H):
    m,p=mats(t,z)
    z=np.linalg.solve(m,p)@z
    hist.append(z)
for r in q['rows']:
    cuts=set(r['ckpts'])
    assert len(cuts)==r['K']
    cur=hist[-1]
    errors=[]
    for t in reversed(range(H)):
        if t+1 in cuts:
            cur=hist[t+1]
        prev=cur
        for _ in range(16):
            m,p=mats(t,prev)
            nxt=np.linalg.solve(p,m@cur)
            if np.linalg.norm(nxt-prev)<1e-14:
                break
            prev=nxt
        cur=nxt
        errors.append(np.linalg.norm(cur-hist[t]))
    print(r['K'],r['mode'],'source endpoint %.4g local endpoint %.4g max trajectory %.4g at t=%d'%(r['z0_err'],errors[-1],max(errors),H-1-np.argmax(errors)))
