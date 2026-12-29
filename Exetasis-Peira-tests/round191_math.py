"""Run with the research checkout as first argument. Uses only committed counts."""
import json, math, subprocess, sys
data=json.loads(subprocess.check_output(['git','-C',sys.argv[1],'show',
    'e9cd0f89aee1177607f42b6e0fe2975ab996834f:runs_v3/research_round191_part2/results.json']))
geo=data['item4_high_power_overlap_vs_projection']
n=geo['trials_per_gamma']
counts=[round(row['gpu_emp']*n) for row in geo['rows']]
p=sum(counts)/(n*len(counts))
x=sum((a-n*p)**2/(n*p*(1-p)) for a in counts)
assert len(counts)==4
tail=math.erfc(math.sqrt(x/2))+math.sqrt(2*x/math.pi)*math.exp(-x/2)
print('survivors',counts,'pooled',p,'Pearson df=3',x,'nominal p',tail)
def upper(k,n):
    lo,hi=0.,1.
    for _ in range(60):
        mid=(lo+hi)/2
        cdf=sum(math.comb(n,i)*mid**i*(1-mid)**(n-i) for i in range(k+1))
        if cdf>.05:
            lo=mid
        else:
            hi=mid
    return hi
for name,row in data['item5_quora_beir']['policies'].items():
    if name=='active_only_10_0':
        continue
    bounds=[upper(s['active_losses'],s['n_base_ok']) for s in row['per_seed']]
    print(name,'mean dormant',row['mean_dormant_hit10'],'mean nDCG',row['mean_ndcg10'],'max upper bound',max(bounds))
    assert all(abs(b-s['ub95'])<.000006 for b,s in zip(bounds,row['per_seed']))
