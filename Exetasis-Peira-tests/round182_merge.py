"""Independent Round 182 live ranking and validator controls. Pass source Git checkout."""
import subprocess,sys,tempfile
from pathlib import Path
import numpy as np
rev="3ef4d74158e6b7565795506fba3ed7831c48b66e"
with tempfile.TemporaryDirectory() as td:
    root=Path(td)
    for name in 'round182_worker round181_worker research_round158 round154_worker round134_worker round135_worker round136_worker research_round126 round158_worker research_round124 manifold_v1 manifold_v2'.split():
        (root/(name+'.py')).write_bytes(subprocess.check_output(['git','-C',sys.argv[1],'show',rev+':'+name+'.py']))
    sys.path.insert(0,td)
    import research_round158 as p, round182_worker as w
    a,ids,X,Y,*_=p._setup_store(root,'merge','demo',origin=0.,n_facts=16)
    z=np.eye(4)[0]
    w.unified_staged_worker_v182(*a,'S','first',2,1,0,z,.35*z,X,Y,ids)
    ar=w.update_eligibility_atomic_v166(a[1],'S',0,1,'eligible','init')
    w.publish_membership_snapshot_v179(a[1],'demo','S',1,set(range(10)),set(range(10,16)))
    cache=w.AuthBoundCompactCacheV182(max_entries=2,max_bytes=1)
    act,dor,comb,g,auth,mv,revs,why=cache.query_dual_channel_authoritative(a[3],a[1],a[2],'S',z.astype(np.float32),1,7,3,min_auth_rev=ar,expected_store_id='demo',expected_membership_ver=1,expected_gen=1,score_merged=True)
    assert why is None
    with np.load(a[3]) as snap:
        for key in ['Y','X_mig']:
            scores=snap[key][comb]@z
            print(key,'scores',scores.tolist(),'reference',comb[np.lexsort((comb,-scores))].tolist())
    print('served',comb.tolist(),'revisions',revs)
    print('reported',cache.total_cached_bytes(),'actual primary array bytes',[(x.X_comp.nbytes,x.elig_ids.nbytes) for x in cache._entries.values()])
    row=dict(reason=None,exp_reason=None,expected_refusal=False)
    for key,val in dict(store_id='demo',gen=g,ar=auth,mv=mv,revs=revs,act=act.tolist(),dor=dor.tolist(),comb=comb.tolist()).items():
        row['got_'+key]=row['exp_'+key]=val
    ref=dict(row,expected_refusal=True,reason='stale',exp_reason='stale',got_comb=[],got_act=[],got_dor=[],exp_comb=[],exp_act=[],exp_dor=[],got_revs=[99],exp_revs=[])
    print('refused revision 99 accepted',w.evaluate_migration_metrics_v182([row,ref])['passed'])
