"""Review diagnostics for b7e0029. Run from the Arrhetos repository root with Python 3 and NumPy."""
import contextlib
import io
import json
import runpy
import sys
from pathlib import Path
from unittest.mock import patch

ROOT = Path.cwd()
if not (ROOT / "tools/verify.py").is_file() or not (ROOT / "arrhetos/fast.py").is_file():
    sys.exit("Run this script from the root of the Arrhetos checkout.")
sys.path.insert(0, str(ROOT))
from arrhetos import fast

v = runpy.run_path(str(ROOT / "tools/verify.py"))
D = v["D"]
cert = json.loads((ROOT / "certs/rv_published.json").read_text())

def report(label):
    stream = io.StringIO()
    with patch("builtins.open", return_value=io.StringIO(json.dumps(cert))):
        with contextlib.redirect_stdout(stream):
            status = v["main"]("in-memory.json")
    print(label, "exit", status, stream.getvalue().splitlines()[-1])

report("Published")
mu = cert.pop("mu")
report("Missing mu")
cert["mu"] = mu
sv = cert["symbol_values"]
a, b = (next(k for k in sv if sv[k] == n) for n in (19, 9))
cert["quotients"][0] = dict(num=[a]*4, den=[b]*4,
                            pairings=[[[b,b],[a,a],[b,b],[a,a]]])
for name in ("E", "E2"):
    cells = v["union_from"](cert, name == "E2")
    cert["intervals_"+name] = [[str(x), str(y)] for x, y in cells]
    cert["int_"+name] = str(sum(v["digamma_diff"](x,y) for x,y in cells))
cert["c2"] = str(D(sum(cert["MNQ"])) - D(cert["int_E"]) - D(cert["int_E2"]))
cert["mu"] = str((D(cert["c0"])+D(cert["c1"]))/(D(cert["c0"])-D(cert["c2"])))
report("Invalid quotient with recomputed fields")
print("Invalid test value only", cert["mu"][:14])

t = (1,3,2,3,8,7,7,7)
print("Cold start", fast.measure_fast(t))
retry = fast.measure_fast(t, ext=[(-0.2,-10.0,-0.05)])
if retry is not None:
    print("Retry c0, c2", retry[0], retry[7])
    p = fast._SEED["out"]
    print("Exterior", p)
    print("Max exterior residual", max(abs(g) for g in v["grad"](t, *map(lambda x: D(str(x)), p))))
