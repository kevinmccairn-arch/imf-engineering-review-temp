"""Run with NumPy and a Git checkout of Exetasis-Peira as the first argument."""
import contextlib, hashlib, io, json, os, subprocess, sys, tempfile, types, unittest
from pathlib import Path
import numpy as np

def git(*args):
    return subprocess.check_output(["git","-C",sys.argv[1],*args])

def get(path):
    return git("show",rev+":"+path)

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

if __name__ == "__main__":
    parent="9030924a104629b4d09eb747bbe8118f9fa7cc2b"
    items=[("132","0ba75de2d8226c516417cdc1eb896074ec65c331","5773fd455917bc63746c3fa602b2373b994b2bd93f91a339163887d04ac289c7"),
           ("132_part2","d910c5a4298102dda61cce8166e60f9b807cca1b","a7d8b58f6e5c17c5529520bd366dfa2846d7adc7a96947f4bb1e050d9c408a6c"),
           ("132_part3","486acb3d560a21fbedd4356b3963d61ef6f6dde1","35791d7397b9f6225870413c82d53899e3d15c7720bf2261dac025353ad145fd")]
    hashes=["de5df7a72f2eb4dd691c65db22eeb754057bfc8c78a8b65a3a0564d3afa741be","369c4e988124ef21bcb2882fa399262741db3e62f968890d3fbd5da87486428a","1f936f23fd311796d68090b2d63009085022134e4a9fc78c200b227b35d23351"]
    print(sys.platform,sys.version,np.__version__,os.getenv('OPENBLAS_NUM_THREADS'))
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        for n,rev,expected in items:
            base=f"runs_v3/research_round{n}/"
            raw=get(base+"results.json")
            j=json.loads(raw)
            name=f"research_round{n}.py"
            script=get(name)
            assert git("rev-parse",rev+"^").decode().strip()==j["commit"]==parent
            assert digest(raw)==expected==get(base+"MANIFEST.sha256").decode().split()[0]
            assert digest(script)==j["script_sha256"]
            print(n,"verified parent, manifest, script and result")
            assert digest(script)==hashes.pop(0)
            parent=rev
            if n=='132_part3':
                script=script.replace(b'import resource\n',b'') # Linux-only 6b excluded
            (root/name).write_bytes(script)
        for name in ['research_round126','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import importlib
        # Independent sessions in contiguous ranges. Advance the exact RNG stream past prior sessions.
        child="""
import research_round132_part2 as r, inspect, json, sys
lo=int(sys.argv[1])
src=inspect.getsource(r.run_4_unified_10k_trial)
src=src.replace('for s in range(n_sessions):','''for _ in range(3*lo):
        rng.normal(0.,.125,(32,4))
        rng.normal(0.,.25*math.sqrt(.75),(64,4))
    for s in range(lo,lo+1250):''')
r.lo=lo
exec(src,vars(r))
print(json.dumps(r.run_4_unified_10k_trial()))
"""
        procs=[subprocess.Popen([sys.executable,'-B','-c',child,str(lo)],cwd=root,stdout=subprocess.PIPE) for lo in range(0,10000,1250)]
        for n in ['132','132_part3']:
            r=importlib.import_module('research_round'+n)
            for fn in list(vars(r)):
                if fn.startswith('run_') and not fn.startswith('run_6b'):
                    print(fn)
                    print(getattr(r,fn)())
        rows=[]
        for p in procs:
            out=p.communicate()[0].decode()
            assert p.returncode==0
            rows.append(json.loads(out.splitlines()[-1]))
        expected=json.loads(get("runs_v3/research_round132_part2/results.json"))
        truth=next(v for v in expected.values() if isinstance(v,dict) and "sessions" in v)
        for key in ['strict_improvements','breakeven_accepts','strict_harm_accepts','strict_harm_after_useful','defers','non_imp_sessions','reconcile_mismatches','journal_attribution_mismatches']:
            total=sum(z[key] for z in rows)
            print(key,total)
            assert total==truth[key]
        hist={k:sum(z['stage_histogram'][k] for z in rows) for k in ['1','2','3']}
        assert hist==truth['stage_histogram'] and sum(hist.values())==30000
        assert max(z['max_damage_dE'] for z in rows)==truth['max_damage_dE']
        print('10000 sessions matched',hist,'max damage',truth['max_damage_dE'])
