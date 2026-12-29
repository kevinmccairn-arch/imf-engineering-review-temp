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
import round197_check as check
check.rev='644416ecc1dd44ad38964896f70696ff78f92ae6'
with tempfile.TemporaryDirectory() as td:
    for name in ('research_round197_part2','round197_worker','round196_worker','round195_worker','round194_worker','round193_worker','round192_worker','round191_worker','round190_worker','round189_worker','round185_worker','round184_worker','round183_worker','round182_worker','round181_worker','research_round181_part6','round186_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2'):
        (Path(td)/(name+'.py')).write_bytes(check.get(name+'.py'))
    sys.path.insert(0,td)
    import round197_worker as w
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
                print(name,w.accounting_report_v197(items))
            except Exception as exc:
                print(name,type(exc).__name__,str(exc))
    audit()
    import research_round197_part2 as r
    import threading,contextlib,io,time,os,traceback
    r.OUT_DIR=Path(td)/'sidecar'
    r._git_head=lambda:check.rev
    class TestOS:
        def __getattr__(self,name):
            return getattr(os,name)
        def replace(self,src,dst):
            for attempt in range(limit+1):
                try:
                    return os.replace(src,dst)
                except PermissionError as exc:
                    errors.append(exc.winerror)
                    if attempt>=limit or exc.winerror not in (5,32,33): raise
                    time.sleep(min(.001*2**attempt,.032))
    r.os=TestOS()
    for limit in [0,10,10]:
        errors,failures=[],[]
        threading.excepthook=lambda ex:failures.append((ex.exc_type.__name__,[f.name for f in traceback.extract_tb(ex.exc_traceback)]))
        with contextlib.redirect_stdout(io.StringIO()):
            rc=r.main()
        result=json.loads((r.OUT_DIR/'results.json').read_text())
        print('retry limit',limit,'replace errors',len(errors),set(errors),'thread failures',failures,'writes',result['writer_atomic_rewrites'],'reads',result['stats'],'truncation',result['truncated_sidecar_fail_closed_ok'],'rc',rc)
for name in ('p9_merged','p8_merged'):
    ps=[]
    for r in data['policies'][name]['per_seed']:
        k,n=r['active_losses'],r['n_base_ok']
        ps.append(sum(math.comb(n,i)*.05**i*.95**(n-i) for i in range(k+1)))
    print(name,'fixed-policy IUT p',max(ps))
