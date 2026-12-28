import json, math, subprocess, sys
def audit(x):
    if isinstance(x,list):
        for a in x:audit(a)
    if not isinstance(x,dict):return
    if 'baseline_active_hits' in x:
        n,k=x['baseline_active_hits'],x['active_hits_lost_vs_10_0']
        lo,hi=0.,1.
        for _ in range(55):
            m=(lo+hi)/2
            prob=sum(math.exp(math.lgamma(n+1)-math.lgamma(i+1)-math.lgamma(n-i+1)+i*math.log(m)+(n-i)*math.log1p(-m)) for i in range(k+1))
            if prob>.05:lo=m
            else:hi=m
        print(x.get('policy'),k,n,x['active_hit_loss_ub95'],round(hi,6))
    for a in x.values():audit(a)
audit(json.loads(subprocess.check_output(['git','-C',sys.argv[1],'show','4b2290c68214b2e9f80036e11346537667e359c9:runs_v3/research_round181_part6/results.json'])))
