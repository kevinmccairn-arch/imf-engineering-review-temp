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
import round195_check as check
check.rev='6f725ac2120c473d5c7832ac674fcbf8357a64d4'
with tempfile.TemporaryDirectory() as td:
    for name in ('round195_worker','round194_worker','round193_worker','round192_worker','round191_worker','round190_worker','round189_worker','round185_worker','round184_worker','round183_worker','round182_worker','round181_worker','research_round181_part6','round186_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2'):
        (Path(td)/(name+'.py')).write_bytes(check.get(name+'.py'))
    sys.path.insert(0,td)
    import round195_worker as w
    for tag in ['expected_refusal_ok','unexpected_refusal','transient_refusal_ok']:
        records=[(i,'served_ok') for i in range(99)]+[(99,tag)]
        print(tag,w.evaluate_outcomes_v195(100,records,100))
    print('empty schedule',w.evaluate_outcomes_v195(0,[],0))
    for ids in [[False,True],[0.,1.],[0,1]]:
        print(ids,w.evaluate_outcomes_v195(2,[(i,'served_ok') for i in ids],2))
    def audit():
        f=Path(td)/'offset.bin'
        G=mmap.ALLOCATIONGRANULARITY
        f.write_bytes(bytes(2*G+4096))
        a,b=[np.memmap(f,dtype='u1',mode='r',offset=off,shape=(512,)) for off in (0,G)]
        print('two disjoint mappings, granularity',G,'expected 1024',w.accounting_report_v195([a,b]))
        print('read-only views expected 256',w.accounting_report_v195([memoryview(a)[:128],memoryview(a)[256:384]]))
        with tempfile.TemporaryFile() as fh:
            fh.truncate(65536)
            with mmap.mmap(fh.fileno(),4096) as mm:
                print('raw mapping expected',len(mm),'extent',mm.size(),w.accounting_report_v195(mm))
    audit()

# Controlled rank 10 vs 11 near-tie on unit vectors with global-ID tiebreak.
q=np.array([1.,0.])
s=np.r_[np.linspace(.99,.6,9),.5,.5+1e-8]
X=np.column_stack([s,np.sqrt(1-s*s)])
for dt in (np.float64,np.float32):
    scores=X.astype(dt)@q.astype(dt)
    ids=np.lexsort((np.arange(len(scores)),-scores))
    print(dt,'boundary gap',float(scores[ids[9]]-scores[ids[10]]),'rank 10 ID',ids[9])
for name in ('p9_merged','p8_merged'):
    ps=[]
    for r in data['policies'][name]['per_seed']:
        k,n=r['active_losses'],r['n_base_ok']
        ps.append(sum(math.comb(n,i)*.05**i*.95**(n-i) for i in range(k+1)))
    print(name,'fixed-policy intersection-union p at 5%',max(ps))
