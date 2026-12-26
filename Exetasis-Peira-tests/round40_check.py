"""Audit saved counts with Python 3. Supply a local Exetasis-Peira Git checkout."""
import hashlib
import json
import math
import subprocess
import sys

rev = '9dab26a0ebb91852b7cc63d28afe95f4e410bec5'
base = 'runs_v3/research_round40/'

def git(*args):
    return subprocess.check_output(['git','-C',sys.argv[1],*args])

def get(path):
    return git('show',rev+':'+path)

raw = get(base+'results.json')
j = json.loads(raw)
assert git('rev-parse',rev+'^').decode().strip() == j['commit'] == '82e7e10ac9040b1fb7c2d09fdef7a4a4ac6beeda'
digest = hashlib.sha256(raw).hexdigest()
assert digest == get(base+'MANIFEST.sha256').decode().split()[0] == '4fb95b3d243b6349a1eb50fba8b172d1dac40dc49ff16428cb2a914f87a9f0b4'
assert hashlib.sha256(get('research_round40.py')).hexdigest() == j['script_sha256']
print('Verified parent, artifact, manifest and script',j['commit'],digest,j['script_sha256'])
n=j['n_pairs']
assert n==j['n_support']+j['n_contradict']==209
assert j['qwen_sv_parsed_count']==2 and math.isclose(2/n,j['qwen_sv_parse_rate'])
print('Parsed',j['qwen_sv_parsed_count'],'saved examples',len(j['qwen_samples']))
def counts(m):
    return [m['confusion'][k] for k in ('tp_sup','fn_sup_pred_con','fp_con_pred_sup','tn_con')]
metrics=j['metrics']
for name,m in metrics.items():
    a,b,c,d=counts(m)
    k=a+b+c+d
    assert n==m['n'] and k==m['decided'] and n-k==m['abstained']
    assert math.isclose(k/n,m['coverage']) and math.isclose((a+d)/n,m['accuracy_over_all'])
    print(name,'correct',a+d,'wrong',b+c,'abstained',n-k)
    if k:
        fs=2*a/(2*a+b+c)
        fc=2*d/(2*d+b+c)
        for key,x in [('accuracy_when_decided',(a+d)/k),('macro_f1_when_decided',(fs+fc)/2),('support_f1_decided',fs),('contradict_f1_decided',fc)]:
            assert math.isclose(x,m[key])
            print(' ',key,round(x,6))
assert metrics['hybrid_qwen_sv_then_nli']==metrics['nli_binary']
binary=counts(metrics['nli_binary'])
assert binary[0]+binary[1]==j['n_support'] and binary[2]+binary[3]==j['n_contradict']
# Same logits. A tied maximum of classes 0 and 1 would be broken differently.
# Per-pair predictions are absent, so the subset reconstruction assumes no such ties.
a,b,c,d=[x-y for x,y in zip(binary,counts(metrics['nli_3way']))]
print('Previously neutral subset assuming no polarity ties',a,b,c,d)
print('Accuracy',(a+d)/(a+b+c+d),'support recall',a/(a+b),'contradiction recall',d/(c+d))
print('Binary contradiction precision',binary[3]/(binary[1]+binary[3]))
print('Always-support accuracy',j['n_support']/n)
