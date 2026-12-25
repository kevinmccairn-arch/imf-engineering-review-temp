"""Run with --cuda on an sm_120 machine with the repository's compiled library."""
import sys,time,torch as t,statistics
from clutch import cuda_cayley_solve_d as lib
gpu='--cuda' in sys.argv
device='cuda' if gpu else 'cpu'
if gpu:
    assert t.cuda.is_available() and lib._load_lib() is not None
    print(t.cuda.get_device_name(0))
else: print('CPU fallback only')
t.set_num_threads(1)
t.set_default_dtype(t.float64)
t.manual_seed(123)
solve=lib.fused_cayley_solve_batched if gpu else lib.fused_cayley_solve_batched_torch_fallback
class Step(t.autograd.Function):
 @staticmethod
 def forward(ctx,z,A,h):
    y=solve(z,A,h)
    ctx.save_for_backward(z,A,y)
    ctx.h=h
    return y
 @staticmethod
 def backward(ctx,g):
    z,A,y=ctx.saved_tensors
    dz=solve(g.contiguous(),A.T.contiguous(),ctx.h)
    return dz,ctx.h/4*(g+dz).T@(z+y),None
def sync():
 if gpu:t.cuda.synchronize()
for d,b in [(12,64),(24,1024)]:
 X=t.randn(20,d,d,device=device,requires_grad=True)
 Z=t.randn(b,d,device=device,requires_grad=True)
 target=t.randn_like(Z)
 def evaluate(n):
    sync(); start=time.perf_counter()
    A=(X-X.transpose(1,2))/2
    z=Z
    for a in A:
        if n==0:z=z@t.matrix_exp(.05*a).T
        else:
            for _ in range(n):z=Step.apply(z,a,.05/n)
    loss=(z*target).sum()
    dx,dz=t.autograd.grad(loss,(X,Z))
    sync()
    return 1000*(time.perf_counter()-start),z.detach(),dx,dz
 _,ref,gx,gz=evaluate(0)
 for n in (0,1,2,4,8,16):
    _,y,dx,dz=evaluate(n)
    times=[evaluate(n)[0] for i in range(5)]
    err=float((y-ref).norm()/ref.norm())
    energy=float(((y.square().sum(1)/Z.detach().square().sum(1))-1).abs().max())
    grad=max(float((dx-gx).norm()/gx.norm()),float((dz-gz).norm()/gz.norm()))
    print(d,b,n,round(statistics.median(times),3),err,energy,grad,err<=1e-4 and energy<=1e-10 and grad<=1e-4)
