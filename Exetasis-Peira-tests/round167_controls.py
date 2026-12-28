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
    prev="83f5eb5b713e45c0d9af21d30363f3e2e1235991"
    wh="6306cfcc9ecf339594c44f3a64e0b5c930801dd4b43ca512f66cec447b06d5e6"
    items=[]
    for n,last,expected in [
        ("167","e88e356fe857b2790a10af66933fdc769a222502","fde85b3fe3bba157a4d93cfa4918422d0ea77745fb9c35604643e244370b9317"),
        ("167_part2","cfc7ffc906b6260d5c043c62afb6f0f9615ac6e3","83e17ff4da935fa9d42a684a8f72b142bc4a73c147eccbb229d56d2a10ba8471"),
        ("167_part3","9f77df17d198b08ca346d745ec2162237325bb47","7d87712bfd9f1321874bc52396c390bd119c363b55cdf6a25461900f87a0cd98"),
        ("167_part4","e84a1008272d58fba9704853318677df6a60f9fb","77122969c4b29b8b34bdfa83458084918d6d6fa3e3ad2e1776b3bf8240394d14")]:
        items.append((n,last,prev,expected))
        prev=last
    print(sys.platform,sys.version,np.__version__,os.getenv('OPENBLAS_NUM_THREADS'))
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        for n,rev,parent,expected in items:
            base=f"runs_v3/research_round{n}/"
            raw=get(base+"results.json")
            j=json.loads(raw)
            name=f"research_round{n}.py"
            script=get(name)
            assert git("rev-parse",rev+"^").decode().strip()==j["commit"]==parent
            assert digest(raw)==expected
            for line in get(base+"MANIFEST.sha256").decode().splitlines():
                h,file=line.split()
                assert digest(get(base+file))==h
            assert digest(script)==j["script_sha256"]
            print(n,"verified parent, manifest, script and result")

            parent=rev
            assert digest(get('round167_worker.py'))==wh==j.get('worker_sha256',wh) and j['all_ok']
            (root/name).write_bytes(script.replace(b'import resource\n',b'')) # Linux storage only
        for name in ['round167_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import research_round158 as p, round167_worker as w
        import sqlite3, threading, concurrent.futures

        import research_round167 as base, research_round167_part2 as recovery
        for test in (base.test_item_1_concurrent_drainers,base.test_item_2_validate_before_mutation,
                     base.test_item_8_auth_failover,recovery.test_item_3_durable_intent_recovery,
                     base.test_item_4_atomic_read_consistency):
            r=test()
            print(test.__name__,r if "cases" not in r else [k for k,v in r["cases"].items() if v["ok"]])
            assert r.get("all_ok",r.get("ok"))
        # Windows has no resource module. Substitute a -1 sentinel for RSS only.
        import research_round167_part3 as soak
        soak.resource=types.SimpleNamespace(RUSAGE_SELF=0,getrusage=lambda _:types.SimpleNamespace(ru_maxrss=-1024))
        soak._git_head=lambda: items[2][2]
        errors=[]
        threading.excepthook=lambda event:errors.append(str(event.exc_value))
        def measure():
            errors.clear()
            with contextlib.redirect_stdout(io.StringIO()) as log:
                rc=soak.main()
            print(log.getvalue().splitlines()[0],"exit",rc,"thread errors",errors)
            return rc
        assert measure()==0 and not errors
        print("ordinary pending",json.loads((soak.OUT_DIR/"results.json").read_text())["pending_left"])
        original=soak.drain_outbox_exact_once_v167
        once=[True]
        def inject(path):
            if once:
                once.pop()
                raise RuntimeError("deliberate first drainer exception")
            return original(path)
        soak.drain_outbox_exact_once_v167=inject
        print("injected drainer failure")
        measure()
