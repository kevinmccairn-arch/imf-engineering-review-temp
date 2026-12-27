"""Run with NumPy and a Git checkout of Exetasis-Peira as first argument."""
import os,sys,tempfile,subprocess,json
from pathlib import Path
import numpy as np
rev="2eb4dc5dc0e4c357e106037cc468ccc687833dfd"
with tempfile.TemporaryDirectory() as td:
    for f in ['research_round133_part2.py','research_round126.py','round134_worker.py','research_round134_part2.py','research_round124.py','research_round134.py','manifold_v1.py','manifold_v2.py']:
        (Path(td)/f).write_bytes(subprocess.check_output(['git','-C',sys.argv[1],'show',rev+':'+f]))
    sys.path.insert(0,td)
    import research_round134 as r


    path=Path(td)/'research_round133_part2.py'
    path.write_text(path.read_text(encoding='utf8').replace('round133_worker','round134_worker').replace('UnifiedStateStore','UnifiedStateStoreV134').replace('unified_staged_worker_v133','unified_staged_worker_v134'),encoding='utf8')
    root=td
    if True:
        child="""
import research_round133_part2 as r, inspect, json, sys
lo=int(sys.argv[1])
src=inspect.getsource(r.run_3_seed_132400_sql_json_parity)
src=src.replace('for s in range(n_sessions):','''for _ in range(3*lo):
        rng.normal(0.,.125,(32,4))
        rng.normal(0.,.25*math.sqrt(.75),(64,4))
    for s in range(lo,lo+1000):''')
src=src.replace('                if res["decision"] == "accept":','''                actual=VersionedProvisionalMemoryV2.load_state(json.loads(Path(mem).read_text())).mem
                assert np.array_equal(actual[0],m_cur+delta if res["decision"]=="accept" else m_cur)
                if res["decision"] == "accept":''').replace('m_cur + delta - beta_vec','actual[0] - beta_vec')
src=src.replace('            total_sql_records += len(rows)','''            from manifold_v2 import ImmutableIndexStoreV2
            idx=ImmutableIndexStoreV2.load_checkpoint(ck)
            assert np.array_equal(idx._Y,actual.astype(np.float32))
            assert idx._version==len(rows)==len(idx._committed_keys)==cur_rev
            db=sqlite3.connect(stg)
            for key,doc,fid,vid,ver,ph,rj in rows:
                rec=json.loads(rj)
                assert rec["session_id"]==sid and rec["prop_id"]==key and idx._committed_keys[key]==(ver,ph)
                owner,policy,target,status=db.execute("SELECT session_id,policy_hash,target_json,status FROM proposals WHERE prop_id=?",(key,)).fetchone()
                assert (owner,policy,status)==(sid,ph,"committed")
                assert np.array_equal(np.array(json.loads(target)),delta*vid)
            db.close()
            total_sql_records += len(rows)''')
r.lo=lo
exec(src,vars(r))
print(json.dumps(r.run_3_seed_132400_sql_json_parity()))
"""
        procs=[subprocess.Popen([sys.executable,'-B','-c',child,str(lo)],cwd=root,stdout=subprocess.PIPE) for lo in range(0,10000,1000)]
        rows=[]
        for p in procs:
            out=p.communicate()[0].decode()
            assert p.returncode==0
            rows.append(json.loads(out.splitlines()[-1]))
        expected=json.loads(subprocess.check_output(['git','-C',sys.argv[1],'show',rev+':runs_v3/research_round133_part2/results.json']))
        truth=next(v for v in expected.values() if isinstance(v,dict) and "sessions" in v)
        for key in ['strict_improvements','breakeven_accepts','strict_harm_accepts','defers','non_imp_sessions','total_sql_records','sql_json_mismatches']:
            total=sum(z[key] for z in rows)
            print(key,total)
            assert total==truth[key]
        print('10000 Windows sessions matched')
