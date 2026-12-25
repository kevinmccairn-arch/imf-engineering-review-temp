import numpy as np,torch as t,csv
from clutch.symplectic_clutch import SymplecticCayleyClutch
t.set_num_threads(1)
d=dict(np.load('adaptive0.npz'))
cell=SymplecticCayleyClutch(8,4,per_token_gate=False).double()
cell.load_state_dict({k:t.as_tensor(d[k]) for k in cell.state_dict()})
x=t.tensor(d['x'])
def evaluate(s):
 l=t.cat([s[None],x[1:]])
 h=t.zeros(128,8,dtype=t.double)
 for _ in range(64):h,l,_=cell(h,l)
 return t.cat([h,l],1).flatten()
T=t.stack([t.autograd.functional.jvp(evaluate,x[0],v)[1] for v in t.eye(4,dtype=t.double)],dim=1)
v=t.linalg.svdvals(T).numpy()
r=next(csv.DictReader(open('direct.csv')))
np.testing.assert_allclose(v[[0,-1]],[float(r['max_sv']),float(r['min_sv'])],atol=1e-10,rtol=1e-10)
print('JVP check passed',v)
