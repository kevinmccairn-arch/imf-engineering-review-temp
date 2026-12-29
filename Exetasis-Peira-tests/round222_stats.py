"""Recompute one-sided binomial bounds and inspect workload denominators from Git blobs."""
import json,math,subprocess,sys
def result(part):
    raw=subprocess.check_output(['git','-C',sys.argv[1],'show','2b070774276fa0f8f353346da76b779be64cc449:runs_v3/research_round222_part'+part+'/results.json'])
    return json.loads(raw)
def upper(n,x):
    a,b=0.,1.
    for _ in range(80):
        p=(a+b)/2
        cdf=sum(math.comb(n,i)*p**i*(1-p)**(n-i) for i in range(x+1))
        if cdf>.05: a=p
        else: b=p
    return b
nq=result('17_nq_prereg')
for model in [nq]+result('18_model_indep')['models']:
    bounds=[]
    for r in model['seeds']:
        n=r.get('baseline_hits',r.get('baseline_active_hits'))
        x=r.get('losses_p9',r.get('active_losses_p9'))
        u=upper(n,x)
        assert abs(u-r.get('cp_95_upper',r.get('clopper_pearson_95_upper')))<.000001
        bounds.append(u)
        print(model.get('model','MiniLM'),r['seed'],x,n,round(u,8))
    print('maximum',max(bounds))
print('relative gain from rounded means',nq['mean_ndcg10_p9']/nq['mean_ndcg10_ao']-1)
s=result('19_soak1m')
c=s['counts']
total=sum(c[k] for k in ['writes_ok','reads_ok','retries_ok','revocations','reinstatements','migrations'])
assert total==s['n_ops']
print('mix',total,'reads fraction',c['reads_ok']/total,'writes fraction',c['writes_ok']/total,'extra recovery checks',c['recoveries_ok'])
print('consolidation',result('9_fairness_cluster')['item28_consolidation'])
