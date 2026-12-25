from research_round5 import _clutch_exact_sv_corrected
import torch,numpy as np
from clutch.symplectic_clutch import SymplecticCayleyClutch
t=torch
t.manual_seed(77)
c=SymplecticCayleyClutch(8,4,dt=.1,dt_max=.5,tau=.25,per_token_gate=True).double()
g=t.Generator().manual_seed(123)
l=t.randn(4,dtype=t.double,generator=g)
z=t.randn(12,dtype=t.double,generator=g)
for scale in [0,1,5e-9/(c.proj(z[:8]).norm().item())]:
 x=t.cat([t.zeros(8,dtype=t.double),l]) if scale==0 else t.cat([z[:8]*scale,z[8:]])
 J=t.autograd.functional.jacobian(lambda a:t.cat(c(a[None,:8],a[None,8:])[:2],1)[0],x)
 for sig in (False,True):
  sp,sm=_clutch_exact_sv_corrected(c,x[None,:8],x[None,8:],sig)
  print(scale,sig,sp.item(),sm.item(),t.linalg.svdvals(J[:,8:] if sig else J)[[0,-1]].tolist())
rng=np.random.default_rng(45)
K=rng.normal(size=(100000,4,8));K/=np.linalg.norm(K,axis=2,keepdims=True)
V=rng.normal(size=(100000,4,4));y=V[:,0]
pred=np.einsum('bki,bi,bkj->bj',K,K[:,0],V)*8/11
print(((pred-y)**2).mean(),((pred*y).sum(1)/np.linalg.norm(pred,axis=1)/np.linalg.norm(y,axis=1)).mean())
# Check the rectangular signal formula for random orthonormal embeddings.
for _ in range(1000):
 E=np.linalg.qr(rng.normal(size=(12,4)))[0]
 w=rng.normal(size=12)
 b=rng.normal(size=4)
 a=E.T@w
 alpha=a@b
 tr=2+2*alpha+(w@w)*(b@b)
 det=(1+alpha)**2+((w-E@a)@(w-E@a))*(b@b)
 hi=np.sqrt((tr+np.sqrt(max(0,tr*tr-4*det)))/2)
 lo=np.sqrt(det)/hi
 np.testing.assert_allclose(np.linalg.svd(E+np.outer(w,b),compute_uv=False),[hi,1,1,lo],atol=1e-10)
print('1000 rectangular-spectrum checks passed')
