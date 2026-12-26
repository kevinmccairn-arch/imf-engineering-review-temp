"""Run with NumPy and a local Exetasis-Peira checkout as argv[1]."""
import hashlib,json,subprocess,sys
import numpy as np

rev='1570d8a12be07dacdc3bd17995f878b7c38b09af'
base='runs_v3/research_round49/'
def git(*args):
    return subprocess.check_output(['git','-C',sys.argv[1],*args])
def get(path):
    return git('show',rev+':'+path)
raw=get(base+'results.json')
j=json.loads(raw)
assert git('rev-parse',rev+'^').decode().strip()==j['commit']=='ba35bf608f26e4bb675174461e8a7ae1410e3366'
digest=hashlib.sha256(raw).hexdigest()
assert digest==get(base+'MANIFEST.sha256').decode().split()[0]=='6f59e499dfb37114e90353722def21a195297f016fc277d25be25c3428a12b59'
assert hashlib.sha256(get('research_round49.py')).hexdigest()==j['script_sha256']
print('Verified parent, artifact, manifest and script',j['commit'],digest,j['script_sha256'])
def check(a,b):
    np.testing.assert_allclose(a,b,atol=1e-10,rtol=1e-10)

for k,r in j['Q1_repeated_reactivation_3cycles'].items():
    check(r['dq1'],r['rec_q1']-r['act_q1'])
    print(k,'Q0 and Q1 mean error reductions (%)',*[100*(1-r['rec_'+i]/r['act_'+i]) for i in ('q0','q1')])
q=j['Q2_3way_disjoint_exact_var']
print('Relative variance difference (%)',100*(q['emp_var_Q0_exact_rnd']/q['emp_var_Q0_exp']-1))
for k,r in q['horizons'].items():
    ci=r['exp_minus_exact_rnd']
    check(r['exp']-r['exact_rnd'],ci['mean_diff'])
    assert ci['ci95_lo']<ci['mean_diff']<ci['ci95_hi']<0
    print(k,'probe MSE reduction vs random (%)',100*(1-r['exp']/r['exact_rnd']))
q=j['Q4_multi_passage_contradiction']
for k,r in q['cells'].items():
    x=np.array(r['con_rates_3passages'])
    check([x.mean(),x.std()],[r['mean_con_rate'],r['std_con_rate']])
    n=x*q['n_claims']
    check(n,n.round())
    print(k,'contradictions',n.round().astype(int),'total',round(n.sum()))

def rot(i,a):
    m=np.eye(8)
    m[np.ix_([i,i+4],[i,i+4])]=[[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]
    return m
def proj(x):
    return x@x.swapaxes(-1,-2)

q=j['Q3_randomized_periodicity']['summary']
names=['fixed_0.70','fixed_0.85','v3_delay4','v4_freq_aware']
rngs=[np.random.default_rng(49300+k) for k in range(60)]
b=np.linalg.qr(np.stack([g.normal(size=(8,8)) for g in rngs]))[0][:,:,:4]
periods=np.stack([g.integers(20,151,3) for g in rngs])
noise=np.stack([g.normal(size=(900,24,8)) for g in rngs])
c=np.zeros((6,60,8,8))
counter=np.zeros(60)
scores=[]
# Same gap and persistence controller as Round 48.
for t in range(900):
    ang=.7*np.sin(2*np.pi*(t%300)/periods[:,t//300])
    p=proj(np.stack([rot(0,u) for u in ang])@b)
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

avg=scores[25:].mean(0)
check(avg.mean(1),[q[k] for k in names])
print(names,avg.mean(1))
for i in range(3):
    delta=avg[3]-avg[i]
    ci=np.percentile(np.random.default_rng(49).choice(delta,(10000,60)).mean(1),[2.5,97.5])
    print('v4 minus',names[i],delta.mean(),'wins',sum(delta>0),'paired 95% CI',ci)
# Exploratory phase breakdown. Three observations share each seed.
phases=np.stack([scores[max(25,t):t+300].mean(0) for t in (0,300,600)],axis=-1)
for lo,hi in [(20,50),(51,100),(101,150)]:
    mask=(periods>=lo)&(periods<=hi)
    print('period',lo,hi,'n',mask.sum(),'phase means',phases[:,mask].mean(1))
