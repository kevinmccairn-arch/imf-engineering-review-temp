"""Run with NumPy and a local Exetasis-Peira checkout as argv[1]."""
import hashlib,json,subprocess,sys
import numpy as np

rev='0a5c96fb5e19c82fba41d03e46533d004ffe39e6'
base='runs_v3/research_round50/'
def git(*args):
    return subprocess.check_output(['git','-C',sys.argv[1],*args])
def get(path):
    return git('show',rev+':'+path)
raw=get(base+'results.json')
j=json.loads(raw)
assert git('rev-parse',rev+'^').decode().strip()==j['commit']=='1570d8a12be07dacdc3bd17995f878b7c38b09af'
digest=hashlib.sha256(raw).hexdigest()
assert digest==get(base+'MANIFEST.sha256').decode().split()[0]=='d2f7855d102f3554376b4388ab1e6e756f7c95a62b0a40a23e55f4053786171d'
assert hashlib.sha256(get('research_round50.py')).hexdigest()==j['script_sha256']
print('Verified parent, artifact, manifest and script',j['commit'],digest,j['script_sha256'])
def check(a,b):
    np.testing.assert_allclose(a,b,atol=1e-10,rtol=1e-10)

for k,r in j['Q1_persistent_3cycle_reactivation'].items():
    ci=r['cyc_minus_base_q1']
    check(ci['mean_diff'],r['cyc_q1']-r['base_q1'])
    print(k,'Q0 reduction %',100*(1-r['cyc_q0']/r['base_q0']),'Q1 change %',100*ci['mean_diff']/r['base_q1'],'absolute',ci)
q=j['Q2_zero_leak_3way_svd_on_mem']
print('Relative variance difference (%)',100*(q['emp_var_Q0_exact_rnd']/q['emp_var_Q0_exp']-1))
for k,r in q['horizons'].items():
    ci=r['exp_minus_exact_rnd']
    check(r['exp']-r['exact_rnd'],ci['mean_diff'])
    assert ci['ci95_lo']<ci['mean_diff']<ci['ci95_hi']<0
    print(k,'probe MSE reduction vs random (%)',100*(1-r['exp']/r['exact_rnd']))
q=j['Q4_hedge_neg_domain_relevance']
for k,r in q['conditions'].items():
    n=q['n_claims']
    assert sum(r[i] for i in ('neutral','contradicted','supported'))==n
    check([r['con_rate'],r['neu_rate']],[r['contradicted']/n,r['neutral']/n])
    print(k,'contradictions',r['contradicted'],'of',n)

def rot(i,a):
    m=np.eye(8)
    m[np.ix_([i,i+4],[i,i+4])]=[[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]
    return m
def proj(x):
    return x@x.swapaxes(-1,-2)

q=j['Q3_freq_dependent_switching']['summary']
names=['fixed_0.65','fixed_0.70','fixed_0.85','v3_delay4','v5_freq_switch']
rngs=[np.random.default_rng(50300+k) for k in range(60)]
b=np.linalg.qr(np.stack([g.normal(size=(8,8)) for g in rngs]))[0][:,:,:4]
noise=np.stack([g.normal(size=(1000,24,8)) for g in rngs])
c=np.zeros((8,60,8,8))
counter=np.zeros(60)
scores=[]
fast=[]
for t in range(1000):
    rapid=t<250 or 550<=t<800
    ang=.7*np.sin(2*np.pi*(t if t<250 else t-250 if t<550 else t-550)/(25 if rapid else 150)) if t<800 else 0.
    p=proj(rot(0,ang)@b)
    x=np.linalg.cholesky(2*p+.35*np.eye(8))@noise[:,t].transpose(0,2,1)
    sample=proj(x)/24
    g=np.array([.65,.92])[:,None,None,None]
    c[:2]=g*c[:2]+(1-g)*sample
    f,s=proj(np.linalg.eigh(c[:2])[1][...,-4:])
    gap=np.linalg.norm(f-s,axis=(1,2))
    counter=np.clip(counter+np.where(gap>.25,1,-1),0,12)
    d4=np.where(counter>=4,np.clip(.95-.85*np.maximum(0,gap-.14),.68,.96),.95)
    v5=np.where((counter>=2)&(gap>.32),.62,np.where(gap>.20,.80,.95))
    fast.append(v5==.62)
    # Sixth controller knows the phase schedule in advance, for diagnosis only.
    g=np.stack([np.full(60,u) for u in (.65,.70,.85)]+[d4,v5,np.full(60,.70 if rapid else .85)])[:,:,None,None]
    c[2:]=g*c[2:]+(1-g)*sample
    scores.append((proj(np.linalg.eigh(c[2:])[1][...,-4:])*p).sum((2,3))/4)
scores=np.array(scores)

avg=scores[25:].mean(0)
check(avg[:5].mean(1),[q[k] for k in names])
print(names+["schedule_oracle"],avg.mean(1))
for i in range(4):
    delta=avg[4]-avg[i]
    ci=np.percentile(np.random.default_rng(49).choice(delta,(10000,60)).mean(1),[2.5,97.5])
    print('v5 minus',names[i],delta.mean(),'wins',sum(delta>0),'paired 95% CI',ci)

for lo,hi in [(25,250),(250,550),(550,800),(800,1000)]:
    print(lo,hi,'means',scores[lo:hi].mean((0,2)),'v5 fast fraction',np.mean(fast[lo:hi]))
