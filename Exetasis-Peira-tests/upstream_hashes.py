"""Check raw Git objects in a local clone with full history."""
import hashlib
import json
import subprocess
import sys

for rev, name in [
    ("8478d0a", "research_answers"),
    ("f36b0b6", "research_followups"),
    ("1ecfdd6", "nontrivial_grad_check"),
    ("afd6a9a", "research_round3"),
    ("87b9b9b", "research_round4"),
    ("86bef51", "research_round5"),
    ("bbb6ec1", "research_round6"),
    ("e206734", "research_round7"),
]:
    def read(path):
        return subprocess.check_output(["git", "-C", sys.argv[1], "show", rev + ":" + path])
    folder = "runs_v3/" + name + "/"
    data = read(folder + "results.json")
    digest = hashlib.sha256(data).hexdigest()
    assert digest == read(folder + "MANIFEST.sha256").decode().split()[0]
    script = hashlib.sha256(read(name + ".py")).hexdigest()
    payload = json.loads(data)
    assert script == payload["script_sha256"]
    print(rev, name, digest, script, payload.get("commit"))
