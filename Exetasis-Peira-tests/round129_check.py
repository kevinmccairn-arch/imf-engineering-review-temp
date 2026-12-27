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
    parent="fcf20bcf9fea4f563c80347d6d06414032eb6cf8"
    items=[("129","db56299f171ad51eb4aa2df84781d62918007570","c900579cf8634bce7143a0e5c0dfba574b930cfa34f1baf63909d110ac98df04"),
           ("129_part2","89b22d89f33b55d303c53e3d4deb59d7b612289e","d1367da0da6c1b6b7f2194d628568117ce7b373649f05065b18964d43112fd32")]
    hashes=["a68a11ec8f07ca06ece9e1005d7b52bf2c262ea13baaf34232c91178cc77fda0","62edd56e2358e5ada96e731627cb9aea8750281cef924f1026d8c3e0583db588"]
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
            # Drop last file mapping before Windows temporary-directory cleanup.
            if os.name=="nt":
                script=b"".join(line for line in script.splitlines(True) if not line.startswith((b'import resource',b'                r0 = resource',b'                r1 = resource',b'                minflt[pol]',b'                majflt[pol]')))
            (root/name).write_bytes(script.replace(b'        mms.clear()',b'        del mm\n        mms.clear()'))
        (root/"research_round124.py").write_bytes(get("research_round124.py"))
        frozen="runs_v3/research_round128/results.json"
        (root/frozen).parent.mkdir(parents=True)
        (root/frozen).write_bytes(get(frozen))
        for name in ['research_round128','research_round126','manifold_v1','manifold_v2','test_manifold_v1','test_manifold_v2']:
            (root/(name+'.py')).write_bytes(get(name+'.py'))
        sys.path.insert(0,td)
        subprocess.run([sys.executable,'-B','-m','unittest','test_manifold_v1','test_manifold_v2'],cwd=root,stderr=subprocess.STDOUT,check=True)
        import importlib
        for n,_,_ in items:
            r=importlib.import_module('research_round'+n)
            for fn in sorted(vars(r),key=lambda f:f.startswith("run_4_durable")):
                if fn.startswith('run_'):
                    print(fn)
                    result=getattr(r,fn)()
                    if fn.startswith(('run_2','run_3','run_5')): print(result)
                    if fn.startswith('run_6') and os.name=="nt": print('Windows fault counters unavailable, ignore printed fault placeholders')
