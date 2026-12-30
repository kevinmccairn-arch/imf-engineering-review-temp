"""Check the reported five-slice association and decision tradeoff from the published aggregates."""
import json,subprocess,sys,statistics,itertools
def get(part):
    return json.loads(subprocess.check_output(['git','-C',sys.argv[1],'show','ca3afb999f08421935f0668ff6c095e5e886a401:runs_v3/research_round223_part'+part+'/results.json']))
a=get('4_scale_predict')['item13_deff_interference']
x=[v['d_eff'] for v in a['domains']]
y=[v['mean_max_cross_cos'] for v in a['domains']]
r=statistics.correlation(x,y)
print('reported',a['pearson_deff_vs_interf'],'from rounded data',r)
print('leave-one-out', [round(statistics.correlation(x[:i]+x[i+1:],y[:i]+y[i+1:]),5) for i in range(5)])
perms=[statistics.correlation(x,p) for p in itertools.permutations(y)]
print('descriptive absolute correlations at least as large',sum(abs(z)>=abs(r)-1e-12 for z in perms),'of',len(perms),'overlapping comparisons, no independence assumption')
d=get('3_nq_consol')['item14_nq_three_way']
for field in ['mean_ndcg10','mean_active_loss_rate','mean_dormant_hit10','max_cp_95_upper']:
 print(field,'protected minus unrestricted from rounded data',round(d['protected_p9'][field]-d['unrestricted_eligible_p0'][field],6))
