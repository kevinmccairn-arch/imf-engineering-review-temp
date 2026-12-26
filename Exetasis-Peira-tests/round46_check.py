"""Run with NumPy and a local Exetasis-Peira checkout as argv[1]."""
import hashlib,json,subprocess,sys
import numpy as np

rev='aa5487a1c129a280171a7e2d712d262b04ba5129'
base='runs_v3/research_round46/'
def git(*args):
    return subprocess.check_output(['git','-C',sys.argv[1],*args])
def get(path):
    return git('show',rev+':'+path)
raw=get(base+'results.json')
j=json.loads(raw)
assert git('rev-parse',rev+'^').decode().strip()==j['commit']=='9adfd169ec6a85e4daa5d6834e148dafa0edfdf9'
digest=hashlib.sha256(raw).hexdigest()
assert digest==get(base+'MANIFEST.sha256').decode().split()[0]=='92776d4f6e79aea4abe3391fb4e5481f8a2d46db090db6f820446156e7889255'
assert hashlib.sha256(get('research_round46.py')).hexdigest()==j['script_sha256']
print('Verified parent, artifact, manifest and script',j['commit'],digest,j['script_sha256'])
def check(a,b):
    np.testing.assert_allclose(a,b,atol=1e-10,rtol=1e-10)
def count(x):
    check(x,round(x))
    return round(x)

from collections import Counter
import math

for key,r in j['Q1_Q2_Q3_matched_control_selective_react']['horizons'].items():
    for a,b,ci in [('exp_probe','ctrl_probe','exp_minus_matched_ctrl_probe'),('sel_q0','act_q0','sel_minus_act_q0'),('sel_q1','act_q1','sel_minus_act_q1')]:
        check(r[a]-r[b],r[ci]['mean_diff'])
    gain=r['act_q0']-r['sel_q0']
    cost=r['sel_q1']-r['act_q1']
    print(key,'probe improvement %.3f%% Q0 gain %.6f Q1 cost %.6f equal-weight MSE change %.6f'%(100*(1-r['exp_probe']/r['ctrl_probe']),gain,cost,(cost-gain)/2))
# Counterexample: changing the first readout with complementary but misaligned projectors.
v=np.array([1.,1.])/np.sqrt(2)
P=np.outer(v,v)
other=np.eye(2)-P
check(P@other,np.zeros((2,2)))
change=np.array([1.,0.])@P
check(change,[.5,.5])
print('Complementary projectors, output change in true coordinates',change)
q=j['Q4_false_contradictions']
trails=json.loads(get('runs_v3/research_round45/results.json'))['Q3_Q5_bm25_e2e_and_all_209_trails']['all_209_trails']
con=[r for r in trails if r['cf_3way']=='contradicted']
assert len(con)==q['r45_persistent_contradicted_n']
print('R45 contradicted after replacement',len(con),'originally contradicted',sum(r['orig_3way']=='contradicted' for r in con),'unique claims',len({r['claim_id'] for r in con}))
for key,row in q['three_offset_counts'].items():
    assert sum(row.values())==len(trails)
    print(key,row)
print('Marker counts',count(q['negation_marker_rate_false_con']*len(con)),count(q['negation_marker_rate_others']*(len(trails)-len(con))))
for row in j['Q5_ckpt_10seeds_max_seg']['rows']:
    print('K',row['K'],'adaptive/fixed median worst error %.4f'%(row['adaptive_med_max_seg']/row['fixed_med_max_seg']),'reported adaptive wins',row['adaptive_wins_max_seg_of_10'])
def rot(i,a):
    m=np.eye(8)
    m[np.ix_([i,i+4],[i,i+4])]=[[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]
    return m
def proj(x):
    return x@x.swapaxes(-1,-2)


q=j['Q6_long_nonstationary_stream']
rngs=[np.random.default_rng(46600+k) for k in range(60)]
b=np.linalg.qr(np.stack([g.normal(size=(8,8)) for g in rngs]))[0][:,:,:4]
b1=rot(0,1.3)@rot(1,1.)@b
b2=rot(2,1.1)@b1
ns=np.full((60,2400),.35)
for i,g in enumerate(rngs):
    for _ in range(18):
        start=g.integers(30,2380)
        ns[i,start:start+g.integers(1,6)]=10.
noise=np.stack([g.normal(size=(2400,24,8)) for g in rngs])
c=np.zeros((6,60,8,8))
counter=np.zeros(60)
fast=np.zeros(60,bool)
scores=[]
for t in range(2400):
    basis=b if t<350 or t>=2100 else b2 if 1450<=t<1800 else b1
    if 700<=t<1100:
        basis=rot(0,.7*math.sin(2*math.pi*(t-700)/60))@b1
    p=proj(basis)
    x=np.linalg.cholesky(2*p+ns[:,t,None,None]*np.eye(8))@noise[:,t].transpose(0,2,1)
    sample=proj(x)/24
    g=np.array([.65,.92])[:,None,None,None]
    c[:2]=g*c[:2]+(1-g)*sample
    f,s=proj(np.linalg.eigh(c[:2])[1][...,-4:])
    gap=np.linalg.norm(f-s,axis=(1,2))
    counter=np.clip(counter+np.where(gap>.25,1,-1),0,12)
    fast=np.where(fast,gap>=.18,counter>=4)
    scale=np.clip(.95-.85*np.maximum(0,gap-.14),.68,.96)
    gamma=np.stack([np.full(60,.85),*[np.where(flag,scale,.95) for flag in (counter>=3,counter>=4,fast)]])

    g=gamma[:,:,None,None]
    c[2:]=g*c[2:]+(1-g)*sample
    scores.append((proj(np.linalg.eigh(c[2:])[1][...,-4:])*p).sum((2,3))/4)

scores=np.array(scores)
avg=scores[40:].mean(0)
for i,key in enumerate(('fixed_0.85','v3_delay3','v3_delay4','v4_hyst_fixed')):
    check(avg[i].mean(),q['summary'][key])
    print(key,avg[i].mean())
for i,key in [(0,'delay4_minus_fixed'),(3,'delay4_minus_v4')]:
    diff=avg[2]-avg[i]
    bounds=np.percentile(np.random.default_rng(1 if i==0 else 2).choice(diff,(10000,60)).mean(1),[2.5,97.5])
    check([diff.mean(),*bounds],[q[key][k] for k in ('mean_diff','ci95_lo','ci95_hi')])
    print(key,diff.mean(),bounds,'wins',sum(diff>0),'of 60')
edges=[40,350,700,1100,1450,1800,2100,2400]
for lo,hi in zip(edges,edges[1:]):
    a=scores[lo:hi].mean((0,2))
    print('steps',lo,hi-1,'delay4 minus fixed %.7f minus V4 %.7f'%(a[2]-a[0],a[2]-a[3]))
