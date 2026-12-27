"""Extend the Round 149 Part 2 fixture and run Part 3 selection with in-memory row reads on Windows."""
from pathlib import Path
import sys, subprocess, tempfile, inspect
import numpy as np
with tempfile.TemporaryDirectory() as td:
    for name in ["research_round149_part2","round149_worker","round134_worker","round135_worker","manifold_v1","manifold_v2","research_round124","research_round126","research_round149_part3"]:
        Path(td,name+".py").write_bytes(subprocess.check_output(["git","-C",sys.argv[1],"show","60f6897a9904e443bc7c4dee0002f99470c97b61:"+name+".py"]))
    sys.path.insert(0,td)
    import research_round149_part2 as p
    s=inspect.getsource(p.run_3_same_fact_two_genuine_incidents)
    s=s[:s.index("        ok = (")]+"""
        assert f0_blocked and not e2['eligible']
        for value,key in [(.125,proof_1),(.25,proof_2),(.25,proof_2)]:
            res=reconstruct_origin_verified_v149(*a[1:],"S",0,value*x0,key)
            eligible=get_row_eligibility(a[1],"S",0)["eligible"]
            top=retrieve_eligible_top_k(a[3],a[1],"S",x0,k=1)
            print(value,"replay",res["replayed"],"eligible",eligible,"read",top)
            assert eligible==(value==.25)
            if eligible: assert top[0]["fact_id"]==0 and top[0]["score"]==.25
"""
    env=vars(p).copy()
    exec(s,env)
    env["run_3_same_fact_two_genuine_incidents"]()
    code=Path(td,"research_round149_part3.py").read_text(encoding="utf8")
    code=code[code.index("def _bounded_certified_topk"):code.index("def _eval_method")]
    env.update(_pread_rows=lambda fd,ids,d: fd[ids],Tuple=tuple)
    exec(code,env)
    for n in (0,1,3,4,5,16):
        D=np.eye(16,dtype=np.float32)[:n]
        q=np.arange(16,dtype=float)
        try: print("eligible",n,"k=5",env["_bounded_certified_topk"](D@q,np.zeros(n),q,D,16))
        except Exception as exc: print("eligible",n,type(exc).__name__,str(exc))
