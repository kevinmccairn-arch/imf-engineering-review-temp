"""Run with NumPy and a local Exetasis-Peira checkout as argv[1]."""
import hashlib,json,subprocess,sys
import numpy as np

rev='c26239d123dac954f401e7f23c6c5782be97a65b'
base='runs_v3/research_round47/'
def git(*args):
    return subprocess.check_output(['git','-C',sys.argv[1],*args])
def get(path):
    return git('show',rev+':'+path)
raw=get(base+'results.json')
j=json.loads(raw)
assert git('rev-parse',rev+'^').decode().strip()==j['commit']=='aa5487a1c129a280171a7e2d712d262b04ba5129'
digest=hashlib.sha256(raw).hexdigest()
assert digest==get(base+'MANIFEST.sha256').decode().split()[0]=='1a9ccc01df5f848e8fca3c0f4075031307cf72a16f5d557c07a1a67463c825a5'
assert hashlib.sha256(get('research_round47.py')).hexdigest()==j['script_sha256']
print('Verified parent, artifact, manifest and script',j['commit'],digest,j['script_sha256'])
def check(a,b):
    np.testing.assert_allclose(a,b,atol=1e-10,rtol=1e-10)
def count(x):
    check(x,round(x))
    return round(x)

from collections import Counter
import math


for key,r in j['Q1_Q2_orth_reactivation_and_var_ctrl']['horizons'].items():
    for a,b,k in [('exp_probe','randq0_var_probe','exp_minus_randq0_var_probe'),('orth_q1','naive_q1','orth_minus_naive_q1'),('orth_q1','act_q1','orth_minus_act_q1')]:
        check(r[a]-r[b],r[k]['mean_diff'])
    before=r['naive_q1']-r['act_q1']
    after=r['orth_q1']-r['act_q1']
    gain=r['act_q0']-r['orth_q0']
    fraction=gain/(r['act_q0']-r['naive_q0'])
    print(key,'Q0 gain %.6f retained %.2f%% Q1 change %.6f (%.2f%%)'%(gain,100*fraction,after,100*after/r['act_q1']))
    print('Q1 change reported CI',r['orth_minus_act_q1']['ci95_lo'],r['orth_minus_act_q1']['ci95_hi'])
    if before>0:
        print('Excess Q1 error removed %.2f%%'%(100*(1-after/before)))
    print('Equal-weight MSE naive/orth',*[round((r[m+'_q0']+r[m+'_q1'])/2,7) for m in ['naive','orth']])
    print('Probe reduction vs random %.2f%%'%(100*(1-r['exp_probe']/r['randq0_var_probe'])))
q=j['Q4_false_contradiction_causes']
n=q['n_pairs']
neg=q['n_neg_claims']
for name,r in q['conditions'].items():
    assert sum(r[k] for k in ['supported','contradicted','neutral'])==n
    check(r['contradicted']/n,r['false_con_rate_all'])
    a=count(r['false_con_rate_neg_claims']*neg)
    b=count(r['false_con_rate_pos_claims']*(n-neg))
    assert a+b==r['contradicted']
    print(name,'contradictions',a+b,'marker',a,'/',neg,'other',b,'/',n-neg)
def rot(i,a):
    m=np.eye(8)
    m[np.ix_([i,i+4],[i,i+4])]=[[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]
    return m
def proj(x):
    return x@x.swapaxes(-1,-2)



q=j['Q3_periodic_lag_diagnosis']
names=['fixed_0.70','fixed_0.85','v3_delay4','v3_fast_periodic']
for period in (30,45,60,90,120):
    ref=q['periods'].get('P='+str(period))
    rngs=[np.random.default_rng(47300+10*period+k) for k in range(60)]
    b=np.linalg.qr(np.stack([g.normal(size=(8,8)) for g in rngs]))[0][:,:,:4]
    noise=np.stack([g.normal(size=(360,24,8)) for g in rngs])
    c=np.zeros((6,60,8,8))
    counter=np.zeros(60)
    truth=[]
    scores=[]
    for t in range(360):
        p=proj(rot(0,.7*math.sin(2*math.pi*t/period))@b)
        truth.append(p)
        x=np.linalg.cholesky(2*p+.35*np.eye(8))@noise[:,t].transpose(0,2,1)
        sample=proj(x)/24
        g=np.array([.65,.92])[:,None,None,None]
        c[:2]=g*c[:2]+(1-g)*sample
        f,s=proj(np.linalg.eigh(c[:2])[1][...,-4:])
        gap=np.linalg.norm(f-s,axis=(1,2))
        counter=np.clip(counter+np.where(gap>.25,1,-1),0,12)
        d4=np.where(counter>=4,np.clip(.95-.85*np.maximum(0,gap-.14),.68,.96),.95)
        fast=np.where(counter>=2,np.clip(.90-1.10*np.maximum(0,gap-.12),.55,.94),.92)
        g=np.stack([np.full(60,.70),np.full(60,.85),d4,fast])[:,:,None,None]
        c[2:]=g*c[2:]+(1-g)*sample
        if t>=60:
            est=proj(np.linalg.eigh(c[2:])[1][...,-4:])
            scores.append(np.einsum('msij,lsij->lms',est,np.stack(truth[-13:][::-1]))/4)
    overlap=np.mean(scores,axis=0)
    lag=overlap.argmax(0).mean(1)
    avg=overlap[0].mean(1)
    print('Period',period,'source replay' if ref else 'additional test')
    for i,name in enumerate(names):
        if ref:
            check([avg[i],lag[i]],[ref[name]['mean_overlap'],ref[name]['mean_lag_steps']])
        print(name,'overlap %.7f lag %.4f'%(avg[i],lag[i]))
    for idx in (0,1,2):
        x=overlap[0,3]-overlap[0,idx]
        ci=np.percentile(np.random.default_rng(47).choice(x,(10000,60)).mean(1),[2.5,97.5])
        print('fast minus',names[idx],'%.7f [%.7f, %.7f]'%(x.mean(),*ci))
