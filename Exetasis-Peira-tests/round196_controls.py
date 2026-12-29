"""Run with the research checkout as first argument. Uses only committed counts."""
import json, math, subprocess, sys
data=json.loads(subprocess.check_output(['git','-C',sys.argv[1],'show',
    '6f725ac2120c473d5c7832ac674fcbf8357a64d4:runs_v3/research_round195_part2/results.json']))
def upper(k,n,alpha=.05):
    lo,hi=0.,1.
    for _ in range(60):
        mid=(lo+hi)/2
        cdf=sum(math.comb(n,i)*mid**i*(1-mid)**(n-i) for i in range(k+1))
        if cdf>alpha:
            lo=mid
        else:
            hi=mid
    return hi
for name,row in data['policies'].items():
    if name=='active_only_10_0':
        continue
    bounds=[upper(s['active_losses'],s['n_base_ok']) for s in row['per_seed']]
    print(name,'mean dormant',row['mean_dormant_hit10'],'mean nDCG',row['mean_ndcg10'],'max upper bound',max(bounds))
    print('five-mask Bonferroni maximum',max(upper(s['active_losses'],s['n_base_ok'],.01) for s in row['per_seed']))
    print('20 comparison maximum',max(upper(s['active_losses'],s['n_base_ok'],.05/20) for s in row['per_seed']))
    assert all(abs(upper(s['active_losses'],s['n_base_ok'],.05/20)-s['ub95_bonf20'])<.000006 for s in row['per_seed'])
    if name.startswith('p9'):
        for s in row['per_seed']:
            print('seed, losses, baseline, upper',s['seed'],s['active_losses'],s['n_base_ok'],s['ub95'])
    assert all(abs(b-s['ub95'])<.000006 for b,s in zip(bounds,row['per_seed']))

import numpy as np, tempfile, mmap
from pathlib import Path
import round196_check as check
check.rev='6a5987ef9223101da3fa982a5fff5397ec1f27b0'
with tempfile.TemporaryDirectory() as td:
    for name in ('round196_worker','round195_worker','round194_worker','round193_worker','round192_worker','round191_worker','round190_worker','round189_worker','round185_worker','round184_worker','round183_worker','round182_worker','round181_worker','research_round181_part6','round186_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2'):
        (Path(td)/(name+'.py')).write_bytes(check.get(name+'.py'))
    sys.path.insert(0,td)
    import round196_worker as w
    for sched, rec, floor in [
        ({},[],.99),({False:'must_serve'},[(0,'served_ok')],.99),
        ({0:'must_serve'},[(0,'served_ok')],-1),
        ({0:'must_serve'},[(0,'transient_refusal_ok')],.99)]:
        print(sched,rec,floor,w.evaluate_schedule_v196(sched,rec,floor))
    def audit():
        G=mmap.ALLOCATIONGRANULARITY
        f=Path(td)/'offset.bin'
        f.write_bytes(bytes(2*G+4096))
        a,b=[np.memmap(f,mode='r',dtype='u1',offset=x,shape=(n,)) for x,n in [(0,512),(G,1024)]]
        for name,items in [('forward',[a,b]),('reversed',[b,a]),('strided',[a[::2]]),('strided memoryview',[memoryview(a)[::2]])]:
            try:
                print(name,w.accounting_report_v196(items))
            except Exception as exc:
                print(name,type(exc).__name__,str(exc))
    audit()
for name,row in data['policies'].items():
    if name=='active_only_10_0': continue
    ps=[]
    for r in row['per_seed']:
        k,n=r['active_losses'],r['n_base_ok']
        ps.append(sum(math.comb(n,i)*.05**i*.95**(n-i) for i in range(k+1)))
    print(name,'fixed-policy IUT p',max(ps))
# Repeat the same rotations and split <= into strict reversals and ties.
d=384
for gap in [1e-6,1e-7,1e-8]:
    rng=np.random.default_rng(19605)
    q=rng.normal(size=d);q/=np.linalg.norm(q)
    u=rng.normal(size=d);u-=(u@q)*q;u/=np.linalg.norm(u)
    x1,x2=[s*q+np.sqrt(1-s**2)*u for s in (.65,.65-gap)]
    margins=[]
    for _ in range(1000):
        v=rng.normal(size=d);v-=(v@q)*q;v/=np.linalg.norm(v)
        a,b=[(x-2*(x@v)*v).astype('f')@q.astype('f') for x in (x1,x2)]
        margins.append(a-b)
    m=np.array(margins)
    print('gap',gap,'strict reversals',sum(m<0),'ties',sum(m==0),'preserved',sum(m>0))
