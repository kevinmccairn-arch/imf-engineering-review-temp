import torch as t,numpy as np,json,research_round6 as r
from pathlib import Path
from clutch.symplectic_clutch import SymplecticCayleyClutch
from research_round6 import _clutch_sv_exact
def get(p):return (Path(r.__file__).parent/p).read_text()
t.set_num_threads(1)
t.manual_seed(77)
c=SymplecticCayleyClutch(8,4,dt=.1,dt_max=.5,tau=.25,per_token_gate=True).double()
g=t.Generator().manual_seed(123)
l=t.randn(4,dtype=t.double,generator=g)
h=t.randn(8,dtype=t.double,generator=g)
z=t.randn(12,dtype=t.double,generator=g)
for x in (t.cat([h*0,l]),z,t.cat([h*(5e-9/c.proj(h).norm().item()),l])):
 J=t.autograd.functional.jacobian(lambda a:t.cat(c(a[None,:8],a[None,8:])[:2],1)[0],x)
 for sig in (False,True):
  sp,sm=_clutch_sv_exact(c,x[None,:8],x[None,8:],sig)
  ref=t.linalg.svdvals(J[:,8:] if sig else J)
  print('signal',sig,sp.item(),ref[0].item(),abs(sp.item()/ref[0].item()-1))
  if sig:
   c.zero_grad()
   ((sp-sm)**2).mean().backward()
   print('nonfinite gradients',sum((~t.isfinite(p.grad)).sum().item() for p in c.parameters() if p.grad is not None))
def delta(d,K):
 r=1-1/d
 A=1-2/d+2/(d*(d+2))
 out=[]
 for i in range(1,K+1):
  y=1
  for j in range(i,K):y=A*y+(1-r**j)/(d+2)+1/d
  out.append(1+y-2*r**(K-i))
 return np.mean(out)
grid=json.loads(get('runs_v3/research_round6/results.json'))['Q5_memory_capacity_scaling']['grid']
for row in grid:
 d,K=row['dk'],row['K']
 e=delta(d,K)
 if (d,K) in ((8,4),(8,128),(32,16),(128,64)) or (1<K<d and e>=row['mse_theory']): print(d,K,row['mse_theory'],row['mse_delta_rule'],e)
print('mae', np.mean([abs(delta(r['dk'],r['K'])-r['mse_delta_rule']) for r in grid]))
def safe_gap(w,v,d_h):
 a=w[:,d_h:]; b=v[:,d_h:]
 dot=(a*b).sum(1)
 b2=b.square().sum(1)
 S=2+2*dot+w.square().sum(1)*b2
 P=(1+dot)**2+w[:,:d_h].square().sum(1)*b2
 return S-2*t.sqrt(P.clamp_min(1e-30))
original=r._exact_sv_rect_signal_torch
for seed in range(3):
 for safe in (False,True):
  t.manual_seed(seed)
  cell=SymplecticCayleyClutch(8,4,dt=.1,dt_max=.5,tau=.25,per_token_gate=True).double()
  dec=t.nn.Linear(12,4,bias=False).double()
  x=t.randn(32,4,dtype=t.double)
  h,l=t.zeros(32,8,dtype=t.double),x
  r._exact_sv_rect_signal_torch=safe_gap if safe else original
  penalty=0
  for _ in range(32):
   y=_clutch_sv_exact(cell,h,l,rect_signal=True)
   penalty+=(y if safe else (y[0]-y[1])**2).mean()
   h,l,_=cell(h,l)
  loss=(dec(t.cat([h,l],1))-x).square().mean()+.5*penalty/32
  loss.backward()
  print('seed',seed,'safe',safe,'loss',loss.item(),'nonfinite cell gradients',sum((~t.isfinite(p.grad)).sum().item() for p in cell.parameters() if p.grad is not None))
r._exact_sv_rect_signal_torch=original
