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
    parent="486acb3d560a21fbedd4356b3963d61ef6f6dde1"
    items=[("133","e85bbe99a60cfdbf3dc60c929de6085d65fcaf7d","1fe2c14455444d339bd5be66e75f37a3ff81a75a999db0b3962d3797d54a9d39"),
           ("133_part2","9fcb318355e8553f6812dd1cefe6f0f5d0c92757","2fbfe0d0c4956d3796e9b03ee61fb01b3bfad8b91f7194488985d23d1cd16134"),
           ("133_part3","4e6076cff883fcd8b4bd1190ad9dfd65d32dd06e","ce48eba51746a2aab3d31a2bbb338b12ec3058e31ee8b90bdaa285c861e9ce10")]
    hashes=["19589e61ef9a57b6df21ce0012e77ddad7d885e68aa8e699be0b64a7c3068e60","7c216edfe534ffee14a98bc133ff49712029fbc5494dc9e0144c0121445cf53c","037b3ce48c14da712b4bc079363d46ef479cf5e7481a1944872f8ff0b098c652"]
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
            assert digest(get('round133_worker.py'))=='1661c6e1e4a545aa4bf2c510e6ea814015dbfa0f06b9d934a9244a655a200bff'
            (root/name).write_bytes(script)
        for name in ['round133_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import importlib
        # Independent sessions in contiguous ranges. Advance the exact RNG stream past prior sessions.
        child="""
import research_round133_part2 as r, inspect, json, sys
lo=int(sys.argv[1])
src=inspect.getsource(r.run_3_seed_132400_sql_json_parity)
src=src.replace('for s in range(n_sessions):','''for _ in range(3*lo):
        rng.normal(0.,.125,(32,4))
        rng.normal(0.,.25*math.sqrt(.75),(64,4))
    for s in range(lo,lo+1000):''')
r.lo=lo
exec(src,vars(r))
print(json.dumps(r.run_3_seed_132400_sql_json_parity()))
"""
        procs=[subprocess.Popen([sys.executable,'-B','-c',child,str(lo)],cwd=root,stdout=subprocess.PIPE) for lo in range(0,10000,1000)]
        for n in ['133','133_part2']:
            r=importlib.import_module('research_round'+n)
            for fn in list(vars(r)):
                if fn.startswith('run_') and fn!='run_3_seed_132400_sql_json_parity':
                    print(fn)
                    print(getattr(r,fn)())
        rows=[]
        for p in procs:
            out=p.communicate()[0].decode()
            assert p.returncode==0
            rows.append(json.loads(out.splitlines()[-1]))
        expected=json.loads(get("runs_v3/research_round133_part2/results.json"))
        truth=next(v for v in expected.values() if isinstance(v,dict) and "sessions" in v)
        for key in ['strict_improvements','breakeven_accepts','strict_harm_accepts','defers','non_imp_sessions','total_sql_records','sql_json_mismatches']:
            total=sum(z[key] for z in rows)
            print(key,total)
            assert total==truth[key]
        print('10000 Windows sessions matched')
