import hashlib,json,subprocess,sys
import numpy as np
rev='2391ff3a1fd17eef8b6001e7b04fc8d8a79e4d46'
def git(*args):
    return subprocess.check_output(['git','-C',sys.argv[1],*args])
def get(p):
    return git('show',rev+':'+p)
base='runs_v3/research_round37/'
raw=get(base+'results.json')
j=json.loads(raw)
assert git('rev-parse',rev+'^').decode().strip()==j['commit']=='592185e10df25fe32be3e81f5a2e53ab3dde306e'
assert hashlib.sha256(raw).hexdigest()==get(base+'MANIFEST.sha256').decode().split()[0]=='261b1ed2bbbc2e173e4cd76dd4e38aaf7c10d335777b66214b32a33ac6c0e8fb'
assert hashlib.sha256(get('research_round37.py')).hexdigest()==j['script_sha256']
print('Verified parent, manifest, result and script',hashlib.sha256(raw).hexdigest(),j['script_sha256'])
q,d,c,u,v=[j[next(k for k in j if k.startswith('Q%d_'%i))] for i in range(1,6)]
for name in ['score_only','score_plus_b2_topk']:
    rate=1000*q['batch']/q[name+'_ms_per_batch']
    assert abs(rate-q[name+'_qps'])<1e-8
    print(name,rate)
for m in ['b1','b2']:
    print(m,'implied full sets',q[m+'_exact_set_equality']*q['n_queries'],'of',q['n_queries'])
for scenario,r in d.items():
    print(scenario)
    a={}
    for k,data in r['per_seed'].items():
        for label,values in data.items():
            assert len(values)==30 and abs(np.mean(values)-r['summary'][k][label])<1e-12
        a[k]=np.array(data['overall'])
        np.testing.assert_allclose(a[k],np.mean([data['chg'],data['sta']],axis=0),atol=1e-12,rtol=0)
    b,g,h=[a[k] for k in ('geo_adaptive_blend','auto_geo_int','hedge_per_out')]
    print('gap closed %',100*(g-b).mean()/(g-h).mean())
    for seed,(key,x) in enumerate([('blend_minus_hedge_overall',b-h),('geo_minus_hedge_overall',g-h),('blend_minus_geo_overall',b-g)],1):
        ci=np.percentile(np.random.default_rng(seed).choice(x,(10000,30)).mean(1),[2.5,97.5])
        ref=r['paired_ci95'][key]
        np.testing.assert_allclose([x.mean(),*ci],[ref[t] for t in ('mean_diff','ci95_lo','ci95_hi')],atol=1e-12,rtol=0)
        print(key,x.mean(),ci,'second method wins',sum(x>0))
for k in (4,8,16):
    rows=[model['budgets'][str(k)] for model in c['models']]
    assert len(rows)==5
    for mode in ('fixed','causal'):
        assert all(len(t[mode+'_ck'])==k and t[mode+'_worst_err_bound']==2 for t in rows)
    f,a=[np.median([t[m+'_max_seg_log_gain'] for t in rows]) for m in ('fixed','causal')]
    assert abs(f/a-c['summary']['K='+str(k)]['log_gain_reduction_ratio'])<1e-12
    print('K',k,'fixed, offline calibrated, ratio',f,a,f/a)
for name,r in u['summary'].items():
    vals=list(r['per_regime'].values())
    assert abs(np.mean(vals)-r['mean_all_5'])<1e-12 and min(vals)==r['worst_regime']
    print(name,np.mean(vals),min(vals))
for method in ('sv','hybrid','nli'):
    hits=sum(r[method] for r in v['by_category'].values())
    assert hits==v['structured_'+method+'_correct']
    print(method,hits)
# Distinct template signatures by category. Each subject index determines
# object, polarity and units within each branch of the pinned generator.
counts=[len({(i%8,branch(i)) for i in range(40)}) for branch in
        (lambda i:i%2,lambda i:i<20,lambda i:(i>=20)+(i>=30),lambda i:i%2,lambda i:i%4,lambda i:i%2)]
print('Distinct pairs in generator order',counts,sum(counts))
p=v['scifact_prose_coverage']
assert p['sv_parsed']/p['n_pairs']==p['sv_parse_rate']
print('prose coverage',p['sv_parse_rate'])
