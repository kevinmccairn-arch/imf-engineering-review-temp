"""Run with Python 3 and a local Exetasis-Peira Git checkout as argv[1]."""
import hashlib
import json
import math
import statistics
import subprocess
import sys

rev = '1718bd3d210898b437f3fb9437a0a2176cd13d31'
base = 'runs_v3/research_round38/'

def git(*args):
    return subprocess.check_output(['git', '-C', sys.argv[1], *args])

def get(path):
    return git('show', rev + ':' + path)

raw = get(base + 'results.json')
j = json.loads(raw)
assert git('rev-parse', rev+'^').decode().strip() == j['commit'] == '2391ff3a1fd17eef8b6001e7b04fc8d8a79e4d46'
digest = hashlib.sha256(raw).hexdigest()
assert digest == get(base+'MANIFEST.sha256').decode().split()[0] == '138de9e919955caa7a8341dfa429c2043f2a7629b0a9a35ea20ecf2d6417d48b'
print('Verified parent', j['commit'], 'and manifest', digest)
for path, field in [('research_round38.py','script_sha256'),('relation_extractor.py','extractor_sha256')]:
    assert hashlib.sha256(get(path)).hexdigest() == j[field]
    print(path, j[field])

q = j['Q1_causal_actual_65k']
assert len(q['models']) == 5 and q['horizon'] == 65536
for m in q['models']:
    cuts = m['causal_ckpt_indices']
    assert len(set(cuts)) == m['K_matched'] == 64 and cuts == sorted(cuts)
    print('model',m['model_id'],'last cut',cuts[-1],'remaining',q['horizon']-cuts[-1])
for method,key in [('no_ckpt','no_ckpt'),('fixed_matched_K','fixed'),('causal_online','causal')]:
    median = statistics.median(m[method]['actual_max_seg_err'] for m in q['models'])
    assert median == q['median_'+key+'_max_err']
    print(method,'median maximum error',median)

r = j['Q2_relation_extraction_scifact']
assert r['bare_sv_parsed']/r['n_pairs'] == r['bare_sv_parse_rate']
assert r['sv_parsed_after_extraction']/r['n_pairs'] == r['sv_parse_rate_after_extraction']
assert sum(r['verdict_distribution'].values()) == r['sv_parsed_after_extraction']
print('Parsed before/after',r['bare_sv_parsed'],r['sv_parsed_after_extraction'],'of',r['n_pairs'],r['verdict_distribution'])

for x in j['Q3_controlled_eigengap_causality']['levels']:
    h = x['hedge_per_out_mse']
    diff = x['auto_geo_int_mse'] - h
    ci = x['geo_minus_hedge']
    assert math.isclose(diff,ci['mean_diff'],abs_tol=1e-12)
    print('shift',x['shift_scale'],'geo minus hedge',diff,'relative %',100*diff/h,'reported CI',ci['ci95_lo'],ci['ci95_hi'])

s = j['Q4_unified_controller_v2']['summary']
for method,row in s.items():
    vals = list(row['per_regime'].values())
    assert len(vals)==5 and math.isclose(statistics.mean(vals),row['mean_all_5'],abs_tol=1e-12)
    assert min(vals)==row['worst_regime']
    print(method,'mean',statistics.mean(vals),'minimum',min(vals))
for metric in ['mean_all_5','worst_regime']:
    print(metric,'winner',max(s,key=lambda name:s[name][metric]))
