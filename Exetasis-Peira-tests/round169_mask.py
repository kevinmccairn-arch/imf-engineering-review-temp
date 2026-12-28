"""Windows reranker-only check. No native kernel or cached vectors required."""
import ast, hashlib, subprocess, sys
import numpy as np

rev="4c38848aa0ddbfdba89f0e267e7ab5933a687a5a"
raw=subprocess.check_output(["git","-C",sys.argv[1],"show",rev+":research_round169_part3.py"])
assert hashlib.sha256(raw).hexdigest()=="cc48764e548bf42acad95e04f5f3e3e6865a916eb3b0655eba8de55681e577df"
node=next(n for n in ast.walk(ast.parse(raw)) if isinstance(n,ast.FunctionDef) and n.name=="_rerank")
exec(compile(ast.Module(body=[node],type_ignores=[]),"rerank","exec"))
# Exact proxy for eligible scores and the kernel's sentinel for excluded rows.
# Excluded rows have higher true scores to detect re-entry during exact reranking.
X=np.linspace(-.9,.9,32)[:,None]
q=np.ones(1)
radii=np.zeros(32)
for count in (32,16,15,10,9,1,0):
    valid=np.arange(32)<count
    approx=np.where(valid,X@q,-1e300)
    ids=_rerank(approx,q,1.)
    print("eligible",count,"returned",len(ids),"ineligible",int((~valid[ids]).sum()),"correct",np.array_equal(ids,np.arange(count)[::-1][:10]))
