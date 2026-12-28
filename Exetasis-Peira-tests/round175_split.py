"""Run on a Git checkout of Exetasis-Peira with NumPy, as for round175_check.py."""
import sys, tempfile, subprocess
from pathlib import Path
import numpy as np
with tempfile.TemporaryDirectory() as td:
    root=Path(td)
    for mod in ['round175_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2']:
        (root/(mod+'.py')).write_bytes(subprocess.check_output(['git','-C',sys.argv[1],'show','14a9f2afb230e0fca9b3205ea56b110a8e29bdae:'+mod+'.py']))
    sys.path.insert(0,td)
    import round175_worker as w
    from research_round158 import _setup_store
    a,ids,X,Y,*_=_setup_store(root,'split','split-store',origin=0.,n_facts=16)
    z=np.eye(4)[0]
    w.unified_staged_worker_v175(*a,'S','p1',0,1,0,z,.5*z,X,Y,ids)
    def auth(fid,flag,tag):
        return w.update_eligibility_atomic_v166(a[1],'S',fid,flag,'eligible' if flag else 'revoked',tag)
    ar=auth(0,1,'init')
    ar=auth(10,0,'initial_dormant_block')
    cache=w.AuthBoundCompactCacheV175(max_entries=16)
    def read(active):
        out,g,r,rev,err=cache.query_with_meta(a[3],a[1],a[2],'S',z.astype(np.float32),k=7 if active else 3,min_auth_rev=ar,expected_store_id='split-store',allowed_fact_ids=set(range(10) if active else range(10,16)))
        assert err is None
        return out.tolist(),g,r
    active=read(True)
    auth(0,0,'active_block')
    auth(10,1,'dormant_allow')
    dormant=read(False)
    print('active',active,'dormant',dormant)
    joined=active[0]+dormant[0]
    print('two-call concatenation',joined,'incompatible pair',0 in joined and 10 in joined)
    print('reread active',read(True))
