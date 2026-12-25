"""CPU checks. Put Exetasis-Peira e206734 on PYTHONPATH."""
import torch as t
import numpy as np
import research_round7 as r
t.set_num_threads(1)
print("PyTorch",t.__version__)
for seed in range(3):
 for fn in [r.rectangular_sv_penalty_old,r.rectangular_sv_penalty_smooth]:
  t.manual_seed(seed)
  c=r.SymplecticCayleyClutch(8,4,dt=.1,dt_max=.5,tau=.25,per_token_gate=True).double()
  x=t.randn(8,4,dtype=t.double,generator=t.Generator().manual_seed(10+seed))
  w,v=r._clutch_w_v(c,t.zeros(8,8,dtype=t.double),x)
  fn(w,v,8).mean().backward()
  print(seed,fn.__name__,sum((~t.isfinite(p.grad)).sum().item() for p in c.parameters() if p.grad is not None))
g=t.Generator().manual_seed(99)
args=tuple(t.randn(4,12,dtype=t.double,generator=g,requires_grad=True) for _ in range(2))
print('gradcheck',t.autograd.gradcheck(lambda w,v:r.rectangular_sv_penalty_smooth(w,v,8),args,eps=1e-6,atol=1e-8))
# Untrained Q3 control: retain last item with unit key norm, ignore query.
rng=np.random.default_rng(7)
for update in [False,True]:
 n=10000
 seq=rng.normal(size=(n,20,10))*.25
 k=rng.normal(size=(n,6))
 k/=np.linalg.norm(k,axis=1,keepdims=True)
 k[:,0]+=1.5
 k/=np.linalg.norm(k,axis=1,keepdims=True)
 for low,high in ([(1,6),(10,16)] if update else [(1,6)]):
  y=rng.normal(size=(n,4))
  seq[np.arange(n),rng.integers(low,high,n)]=np.column_stack([k,y])
 guess=np.zeros_like(y)
 for token in seq.transpose(1,0,2):
  flag=abs(np.linalg.norm(token[:,:6],axis=1)-1)<1e-8
  guess[flag]=token[flag,6:]
 print('update',update,'exact',np.sum(np.all(y==guess,axis=1)),'MSE',np.mean((y-guess)**2))
# Expected signal MSE under the Q4 isotropic iid keys and values.
# A sums expected squared readouts over all stored keys, C sums
# expected readout/target products, E is expected squared weight norm per row.
def expected(K,h,d=16):
 E=A=C=0.
 for j in range(K):
  A=(1-2*h/d+2*h*h/(d*(d+2)))*A+j*h*h*(E/(d*(d+2))+1/d)+(1-h)**2*E/d+h*h
  C=(1-h/d)*C+h
  E=(1-(2*h-h*h)/d)*E+h*h
 return 1+(A-2*C)/K
h=np.linspace(0,1,10001)
for K in [4,8,16,32,64,128]:
 e=expected(K,h)
 print('K, eta, min MSE, fixed delta, outer, best linear rank floor',K,h[e.argmin()],e.min(),e[-1],(K-1)/(16+K-1),max(0,1-16/K))
for K in (4,16,128):
 eta=h[expected(K,h).argmin()]
 errors=[]
 for _ in range(20):
  n=512
  m=np.zeros((n,4,16))
  q=np.zeros((n,16))
  target=np.zeros((n,4))
  idx=rng.integers(K,size=n)
  for j in range(K):
   k=rng.normal(size=(n,16))
   k/=np.linalg.norm(k,axis=1,keepdims=True)
   v=rng.normal(size=(n,4))
   q[idx==j]=k[idx==j]
   target[idx==j]=v[idx==j]
   m+=eta*(v-np.einsum('bij,bj->bi',m,k))[:,:,None]*k[:,None,:]
  errors.extend(((np.einsum('bij,bj->bi',m,q)-target)**2).mean(1))
 print('fresh check',K,'predicted',expected(K,eta),'observed',np.mean(errors),'SE',np.std(errors)/np.sqrt(len(errors)))
