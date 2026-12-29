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
    print('20 comparison maximum',max(upper(s['active_losses'],s['n_base_ok'],.05/20) for s in row['per_seed']))
    assert all(abs(b-s['ub95'])<.000006 for b,s in zip(bounds,row['per_seed']))

import numpy as np, tempfile, mmap
from pathlib import Path
import round194_check as check
check.rev='371945adedfab1642648929aa8f58d553ad264a5'
with tempfile.TemporaryDirectory() as td:
    for name in ('research_round194_part2','round194_worker','round193_worker','round192_worker','round191_worker','round190_worker','round189_worker','round185_worker','round184_worker','round183_worker','round182_worker','round181_worker','research_round181_part6','round186_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2'):
        (Path(td)/(name+'.py')).write_bytes(check.get(name+'.py'))
    sys.path.insert(0,td)
    import round194_worker as w
    import research_round194_part2 as follow
    for ids in [None,[False,True],[0.,1.],[0,1]]:
        print('IDs',ids,w.evaluate_concurrent_v194(2,2,0,0,0,0,0,2,seen_request_ids=ids)['passed'])
    for counts in [(100,99,0,1,0,0,0,100),(100,99,0,0,1,0,0,100)]:
        print(counts,w.evaluate_concurrent_v194(*counts,seen_request_ids=list(range(100))))
    def audit():
        path=Path(td)/'example.bin'
        path.write_bytes(bytes(4096))
        maps=[np.memmap(path,mode='r',dtype='u1',offset=x,shape=(512,)) for x in (512,1024,768,2048)]
        for n in (3,4):
            print(n,'worker',w.accounting_report_v194(maps[:n]),'followup',follow.accounting_report_inode_v194(maps[:n]))
        a=maps[0]
        for label,views in [('disjoint slices',[a[:128],a[256:384]]),('same data, mixed views',[a,np.asarray(a)])]:
            print(label,follow.accounting_report_inode_v194(views))
        with tempfile.TemporaryFile() as f:
            f.truncate(65536)
            with mmap.mmap(f.fileno(),4096) as mm:
                print('mapping',len(mm),'file',mm.size(),follow.accounting_report_inode_v194(mm))
    audit()

# Same input and transformation in two precisions. Deliberately place one
# decision threshold at the FP64 top-ten boundary midpoint per query.
rng=np.random.default_rng(19405)
for dtype in (np.float64,np.float32):
    rng=np.random.default_rng(19405)
    q=rng.normal(size=384)
    q/=np.linalg.norm(q)
    v=rng.normal(size=384)
    v-=(v@q)*q
    v/=np.linalg.norm(v)
    X=rng.normal(size=(4096,384))
    X/=np.linalg.norm(X,axis=1,keepdims=True)
    scores=np.sort(X@q)
    threshold=(scores[-10]+scores[-11])/2
    X,v,q=X.astype(dtype),v.astype(dtype),q.astype(dtype)
    before=X@q
    after=(X-2*np.outer(X@v,v))@q
    print(dtype,'max error',np.max(np.abs(before-after)),'top ten threshold flips',np.count_nonzero((before>=threshold)!=(after>=threshold)))
