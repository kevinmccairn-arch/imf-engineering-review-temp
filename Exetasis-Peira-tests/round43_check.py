"""Run with NumPy and the local Exetasis-Peira checkout path as argv[1]."""
import hashlib,json,subprocess,sys
import numpy as np

rev='6b510d37ee06eeca0172cf4dfe5a84160b18b012'
base='runs_v3/research_round43/'
def git(*args):
    return subprocess.check_output(['git','-C',sys.argv[1],*args])
def get(path):
    return git('show',rev+':'+path)
raw=get(base+'results.json')
j=json.loads(raw)
assert git('rev-parse',rev+'^').decode().strip()==j['commit']=='81f316d789118dcc452fa2d99a5b91866063356f'
digest=hashlib.sha256(raw).hexdigest()
assert digest==get(base+'MANIFEST.sha256').decode().split()[0]=='3a6f070f6734f598ce0b003f15e3c3133334f8383488478b4d657c40844b5183'
assert hashlib.sha256(get('research_round43.py')).hexdigest()==j['script_sha256']
print('Verified parent, artifact, manifest and script',j['commit'],digest,j['script_sha256'])
def check(a,b):
    np.testing.assert_allclose(a,b,atol=1e-10,rtol=1e-10)

q=j['Q1_internal_forgetting']
for p in ('Q0','Q1'):
    key='internal_'+p+'_weight_ratio_after_over_before'
    a,h=[q['summary'][m][key] for m in ('auto_geo_int','hedge_per_out')]
    check(a-h,q['geo_minus_hedge_internal_'+p+'_ratio']['mean_diff'])
    print(p,'geo, hedge, difference',a,h,a-h)
for row in j['Q2_complete_process_memory']['rows']:
    print('H',row['H'],row['mode'],'VmHWM MiB %.3f traced KiB %.3f error %.4g time %.2f'%(row['vm_hwm_kib']/1024,row['tracemalloc_peak_bytes']/1024,row['z0_err'],row['elapsed_s']))
r=j['Q4_end_to_end_scifact']
n=r['n_eval_pairs']
def count(x):
    check(x,round(x))
    return round(x)
hits=[count(r['doc_recall_at_'+str(k)]*n) for k in (1,10,32)]
print('Q4 matching documents at 1/10/32',hits,'of',n)
for key,v in r.items():
    if isinstance(v,dict):
        binary=count(v['bin_acc_all']*n)
        decided=count(v['nli3_coverage']*n)
        print(key,'binary correct',binary,'3-way correct',count(decided*v['nli3_acc_decided']),'of',decided,'abstain',n-decided)
        if key.startswith('e2e'):
            print('minimum correct binary labels without paired document',binary-hits[0])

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

rngs=[np.random.default_rng(43300+k) for k in range(60)]
b=np.linalg.qr(np.stack([g.normal(size=(8,8)) for g in rngs]))[0][:,:,:4]
p0,p1=proj(b),proj(rot(0,1.3)@rot(1,1.)@b)
noise=np.stack([g.normal(size=(600,24,8)) for g in rngs])

names=['fixed_0.85','unified_v2','unified_v3_persist','unified_v4_hysteresis']
for width in (3,0,2,4,6):
    fast=np.zeros(60,dtype=bool)
    spikes={t+i for t in (60,110,160,460,530) for i in range(width)}
    c=np.zeros((6,60,8,8))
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
        fast=np.where(fast,gap>=.18,counter>=4)
        gamma=np.stack([v2,np.where(counter>=3,v2,.95),np.where(fast,v2,.95)])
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
    print('Spike width',width,'overlap fixed/v2/v3/v4',overall.mean(1))
    if width==3:
        for i,key in enumerate(names):
            ref=j['Q3_duration_vs_frequency']['summary'][key]
            vals=[overall[i].mean(),0,0,0,rt[i].mean()]
            if i:
                e=events[i-1]
                a=steps[i-1]
                vals[1:4]=[e.mean(),a.mean(),(a/np.maximum(e,1)).mean()]
            check(vals,[ref[k] for k in ('overall','events','steps','dur','rec')])
            print(key,'overlap/events/steps/duration/recovery',*[round(float(x),6) for x in vals])
    for i in (0,2):
        print('v4 minus',names[i],end=' ')
        ci(overall[3]-overall[i],4300+width+i)
