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
    parent="b458c9fb4d067508b8cb375a92bcc2e9a0f6f859"
    items=[("131","590b3ae785ff5370829e262ede5794df1704a9f5","c9a317a274f4feda9e72511cd2b6c85bf96ef042ccc00bdd9dae227fdfea6fb5"),
           ("131_part2","c57da5d3c75d4ad807c379a439655ddff3e09b35","a78f19c82643e38b2a2f6215135dabdfff6790d98b532f60c6cb263a7cd0bfac"),
           ("131_part3","0b0a8c156fd8e34bea4271be167b6d2bc9ae4269","5304bf80cf43e3ce91fa016776d6d66bd9056bd3f04342264a5256803e6b10f6"),
           ("131_part4","9030924a104629b4d09eb747bbe8118f9fa7cc2b","9c8de6c149c223286a4c0b1eb3fc32e4eec9b28b651aec4b17d923b99999c4b8")]
    hashes=["f32d10ba0890dacec22f07f069ddfe15ac3075d68f6cd796d366c71f66eabc0c","7e2441999bb7bd2c627c1e45067338c2a60651e53c5ebca83ae90763be556e3e","0f58590fe4030712cad93bdf67feb2c22c54a6209fb0c47d1e9e37f4f547f629","48f3d6228cf49061dc4d135cc3f55a12e3c7a65a4a53a2cb5918c66824b851cb"]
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
            (root/name).write_bytes(script)
        for name in ['research_round124','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import importlib
        p=subprocess.Popen([sys.executable,'-B','-c','import research_round131_part3 as r; print(r.run_3_unselected_integrated_worker_trial())'],cwd=root,stdout=subprocess.PIPE)
        for n,_,_ in (items[0],items[1],items[3]):
            r=importlib.import_module('research_round'+n)
            for fn in list(vars(r)):
                if fn.startswith('run_'):
                    print(fn)
                    print(getattr(r,fn)())
        print(p.communicate()[0].decode().strip())
        assert p.returncode==0
