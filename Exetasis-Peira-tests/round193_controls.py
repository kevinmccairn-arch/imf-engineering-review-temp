"""Run with the research checkout as first argument. Uses only committed counts."""
import json, math, subprocess, sys
data=json.loads(subprocess.check_output(['git','-C',sys.argv[1],'show',
    '2bb0fbcde449e6c69b82f0b1034d4dfdbe601462:runs_v3/research_round193_part2/results.json']))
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
    assert all(abs(b-s['ub95'])<.000006 for b,s in zip(bounds,row['per_seed']))

import numpy as np, tempfile, mmap
from pathlib import Path
import round193_check as check
check.rev='2bb0fbcde449e6c69b82f0b1034d4dfdbe601462'
with tempfile.TemporaryDirectory() as td:
    for name in ('round193_worker','round192_worker','round191_worker','round190_worker','round189_worker','round185_worker','round184_worker','round183_worker','round182_worker','round181_worker','research_round181_part6','round186_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2'):
        (Path(td)/(name+'.py')).write_bytes(check.get(name+'.py'))
    sys.path.insert(0,td)
    import round193_worker as w
    for counts in [(64000,63999,0,1,0,0,64000),(100,99,1,0,0,0,100),(100,101,0,-1,0,0,100)]:
        print(counts,w.evaluate_concurrent_v193(*counts,seen_request_ids=list(range(counts[0]))))
    for ids in [None,[False,True],[0.,1.]]:
        print('request IDs',ids,w.evaluate_concurrent_v193(2,2,0,0,0,0,2,seen_request_ids=ids))
    with tempfile.TemporaryFile() as f:
        f.truncate(65536)
        with mmap.mmap(f.fileno(),4096) as mm:
            print('mapped length',len(mm),'file extent',mm.size(),'reported',w.unique_backing_bytes_v193(mm))

# Jointly reflect the centroid and residuals while leaving q fixed.
rng=np.random.default_rng(193)
e0,e1,e2=np.eye(384)[:3]
q=.62*e0+math.sqrt(1-.62**2)*e1
u=(e0-.62*q)/math.sqrt(1-.62**2)
p=.614427
c=p*q+math.sqrt(1-p*p)*u
U=rng.standard_normal((4096,384))
U-=np.outer(U@c,c)
U/=np.linalg.norm(U,axis=1,keepdims=True)
Y=.88*c+math.sqrt(1-.88**2)*U
for a in [-.9,0,.5,.95]:
    v=u-(a*u+math.sqrt(1-a*a)*e2)
    v/=np.linalg.norm(v)
    Z=Y-2*np.outer(Y@v,v)
    err=np.max(np.abs(Z@q-Y@q))
    print('alpha',a,'FP64 max score difference',err)
    assert err<1e-12
