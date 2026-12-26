"""Run with NumPy and a local Exetasis-Peira checkout as argv[1]."""
import hashlib,json,subprocess,sys
import numpy as np

rev='ba35bf608f26e4bb675174461e8a7ae1410e3366'
base='runs_v3/research_round48/'
def git(*args):
    return subprocess.check_output(['git','-C',sys.argv[1],*args])
def get(path):
    return git('show',rev+':'+path)
raw=get(base+'results.json')
j=json.loads(raw)
assert git('rev-parse',rev+'^').decode().strip()==j['commit']=='c26239d123dac954f401e7f23c6c5782be97a65b'
digest=hashlib.sha256(raw).hexdigest()
assert digest==get(base+'MANIFEST.sha256').decode().split()[0]=='df4fdee31f1f4db3bf54461a1f8de820f410138e14ae8c7c024c6bbd4fce3a99'
assert hashlib.sha256(get('research_round48.py')).hexdigest()==j['script_sha256']
print('Verified parent, artifact, manifest and script',j['commit'],digest,j['script_sha256'])
def check(a,b):
    np.testing.assert_allclose(a,b,atol=1e-10,rtol=1e-10)
def count(x):
    check(x,round(x))
    return round(x)

from collections import Counter
import math

from round48_lambda_check import choose
q=j['Q1_Q2_lambda_curve_and_empirical_ctrl']
x=np.linspace(0,1,6)
for name,r in q['Q1_lambda_curve'].items():
    rows=[r['curve']['lam=%.1f'%t] for t in x]
    y=np.array([[v['q0_mse'],v['q1_mse']] for v in rows])
    check(y[:,1]-y[0,1],[v['delta_q1'] for v in rows])
    # E(lambda)=base + slope*lambda + mean_squared_displacement*lambda**2
    b,m,c=np.polyfit(x,y,2)
    err=np.max(abs(np.polyval([b[:,None],m[:,None],c[:,None]],x)-y.T))
    assert err<1e-7 and np.all(b>0) and np.all(m+2*b<0)
    for cap,opt in r['constrained_opt'].items():
        limit=float(cap.split('_')[1])
        feasible=[i for i,v in enumerate(rows) if v['delta_q1']<=limit]
        check(opt['lambda_star'],x[min(feasible,key=lambda i:y[i,0])])
    print(name,'max fit residual',err,'full-strength MSE reductions %',100*(1-y[-1]/y[0]))
    print('Q1 displacement at full strength %.8f or %.4f%% of baseline Q1 MSE'%(b[1],100*b[1]/c[1]))
    for fraction in (.01,.05,.10):
        cap=c[1]*fraction
        t=choose(m[0]/2,b[0],m[1]/2,b[1],cap,cap)
        print('illustrative cap %.0f%% lambda %.6f Q0 gain %.7f Q1 error change %.7f'%(fraction*100,t,-m[0]*t-b[0]*t*t,m[1]*t+b[1]*t*t))
v=q['Q2_empirical_match']
print('Q0 random variance relative difference %',100*(v['var_q0_rnd']/v['var_q0_exp']-1))
for k,r in q['Q2_probe_controls'].items():
    print(k,'probe reduction % vs random r1/r10',*[100*(1-r['exp_'+t]/r['rnd_'+t]) for t in ['r1','r10']])
    assert r['exp_r1']<r['shuf_r1']
q=j['Q4_factorial_contradiction_diagnosis']
for k,r in q['cells'].items():
    n=q['n_claims']
    assert r['supported']+r['contradicted']+r['neutral']==n
    check(r['con_rate_all'],r['contradicted']/n)
    check(r['con_rate_neg']*q['n_neg']+r['con_rate_pos']*(n-q['n_neg']),r['contradicted'])
    print(k,'contradictions',r['contradicted'],'of',n)
def rot(i,a):
    m=np.eye(8)
    m[np.ix_([i,i+4],[i,i+4])]=[[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]
    return m
def proj(x):
    return x@x.swapaxes(-1,-2)

q=j['Q3_freq_aware_retention']['summary']
names=['fixed_0.70','fixed_0.85','v3_delay4','v4_freq_aware']
rngs=[np.random.default_rng(48300+k) for k in range(60)]
b=np.linalg.qr(np.stack([g.normal(size=(8,8)) for g in rngs]))[0][:,:,:4]
noise=np.stack([g.normal(size=(1000,24,8)) for g in rngs])
c=np.zeros((6,60,8,8))
counter=np.zeros(60)
scores=[]
# No reversal statistic: the source computes it but never reads it when setting retention.
for t in range(1000):
    ang=.7*math.sin(2*math.pi*t/30) if t<250 else .7*math.sin(2*math.pi*(t-250)/120) if t<550 else .7*math.sin(2*math.pi*(t-550)/30) if t<800 else 0.
    p=proj(rot(0,ang)@b)
    x=np.linalg.cholesky(2*p+.35*np.eye(8))@noise[:,t].transpose(0,2,1)
    sample=proj(x)/24
    g=np.array([.65,.92])[:,None,None,None]
    c[:2]=g*c[:2]+(1-g)*sample
    f,s=proj(np.linalg.eigh(c[:2])[1][...,-4:])
    gap=np.linalg.norm(f-s,axis=(1,2))
    counter=np.clip(counter+np.where(gap>.25,1,-1),0,12)
    d4=np.where(counter>=4,np.clip(.95-.85*np.maximum(0,gap-.14),.68,.96),.95)
    v4=np.where((counter>=2)&(gap>.3),np.clip(.84-.6*(gap-.3),.60,.84),np.where(gap>.18,.82,.94))
    g=np.stack([np.full(60,.70),np.full(60,.85),d4,v4])[:,:,None,None]
    c[2:]=g*c[2:]+(1-g)*sample
    scores.append((proj(np.linalg.eigh(c[2:])[1][...,-4:])*p).sum((2,3))/4)
scores=np.array(scores)
for phase,start,end in [('overall',25,1000),('P30_a',25,250),('P120',250,550),('P30_b',550,800),('stat',800,1000)]:
    avg=scores[start:end].mean(0)
    check(avg.mean(1),[q[k]['overall'] if phase=='overall' else q[k]['phases'][phase] for k in names])
    print(phase,names,avg.mean(1))
    if phase=='overall':
        for i in range(3):
            delta=avg[3]-avg[i]
            print('v4 minus',names[i],delta.mean(),'wins',sum(delta>0),'paired 95% CI',np.percentile(np.random.default_rng(48).choice(delta,(10000,60)).mean(1),[2.5,97.5]))
