"""Run with Python 3 and the repository root as the first argument."""
import os
import sys
from pathlib import Path
from unittest.mock import patch

root = Path(sys.argv[1]).resolve()
os.environ["WVNS_REPO"] = str(root)
sys.path.insert(0, str(root / "tests/vn29-constructor/153-crossover"))
import full_child_gate as gate
import tiled_constructor as tc

def snapshot(grid):
    return {(r, c): v for (r, c), v in grid.cells.items()
            if tc.CHILD_R_MIN <= r <= tc.CHILD_R_MAX and c >= tc.CHILD_C_MIN
            and tc.vn29.NAMES.get(v, "U") != "U"}

if not __debug__:
    raise RuntimeError("Run without -O so gate assertions execute")
grid = tc.fa.build_single_grid("T030", sever_write=False)
before = snapshot(grid)
for _ in range(900):
    grid.step()
after = snapshot(grid)
print("Simulation alone, before / after / new or changed:",
      len(before), len(after), sum(before.get(p) != v for p,v in after.items()))
_, _, result, _ = tc.run_tiled_construction()
print("After host writes:", len(result), {tc.vn29.NAMES[v] for v in result.values()})
print("Negative control with step disabled in memory")
with patch.object(type(grid), "step", lambda self: None):
    try:
        gate.main()
    except AssertionError:
        print("Gate rejected disabled simulation")
    else:
        print("FALSE POSITIVE: gate accepted disabled simulation")
