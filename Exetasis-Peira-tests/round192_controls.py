"""Run with the research checkout as first argument. Uses only committed counts."""
import json, math, subprocess, sys
data=json.loads(subprocess.check_output(['git','-C',sys.argv[1],'show',
    '071321df687db93f011de9a989f63a4f97cb569c:runs_v3/research_round192_part2/results.json']))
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
for name,row in data['item6_full_quora']['policies'].items():
    if name=='active_only_10_0':
        continue
    bounds=[upper(s['active_losses'],s['n_base_ok']) for s in row['per_seed']]
    print(name,'mean dormant',row['mean_dormant_hit10'],'mean nDCG',row['mean_ndcg10'],'max upper bound',max(bounds))
    assert all(abs(b-s['ub95'])<.000006 for b,s in zip(bounds,row['per_seed']))

import numpy as np, tempfile, mmap
from pathlib import Path
import round192_check as check
check.rev='071321df687db93f011de9a989f63a4f97cb569c'
with tempfile.TemporaryDirectory() as td:
    for name in ('round192_worker','round191_worker','round190_worker','round189_worker','round185_worker','round184_worker','round183_worker','round182_worker','round181_worker','research_round181_part6','round186_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2'):
        (Path(td)/(name+'.py')).write_bytes(check.get(name+'.py'))
    sys.path.insert(0,td)
    import round192_worker as w
    for counts in [(64000,63999,0,1,0,0,64000),(100,99,1,0,0,0,100),(100,101,0,-1,0,0,100)]:
        print(counts,w.evaluate_concurrent_v192(*counts))
    with tempfile.TemporaryFile() as f:
        f.truncate(65536)
        with mmap.mmap(f.fileno(),4096) as mm:
            print('mapped length',len(mm),'file extent',mm.size(),'reported',w.unique_backing_bytes_v192(mm))
# One canonical unit residual e2. Compare e0-to-centroid reflectors with
# a joint rotation fixing the query and mapping u1 to each residual direction.
e0,e1,e2=np.eye(384)[:3]
q=.62*e0+math.sqrt(1-.62**2)*e1
u=(e0-.62*q)/math.sqrt(1-.62**2)
p=.614427
def reflect(a,b,x):
    v=a-b
    return x-2*(v@x)/(v@v)*v
base=p*q+math.sqrt(1-p*p)*u
for alpha in [-.9,0,.5,.95]:
    direction=alpha*u+math.sqrt(1-alpha**2)*e2
    c=p*q+math.sqrt(1-p*p)*direction
    def score(noise):
        return q@(.88*c+math.sqrt(1-.88**2)*noise)
    shared=score(reflect(e0,c,e2))
    joint=score(reflect(u,direction,e2))
    print(alpha,'canonical score',shared,'query-fixed score',joint)
    assert abs(joint-.88*p)<1e-12
