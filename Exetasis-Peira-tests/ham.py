import torch as t,time,csv
t.set_num_threads(1)
t.set_default_dtype(t.float64)
I=t.eye(4)
J=t.kron(t.tensor([[0.,-1.],[1.,0.]]),I)
def field(z):
    p,q=z.chunk(2,-1)
    dot=(p*q).sum(-1)
    gate=t.sigmoid(2*dot/(((p.square().sum(-1)+.01)*(q.square().sum(-1)+.01)).sqrt()))
    H=z.square().sum()/2+(gate*((p@M)*q).sum(-1)).sum()
    return t.autograd.grad(H,z,create_graph=True)[0]@J.T
def force(q):
    gate=t.sigmoid(2*(q@w)/(q.norm(dim=-1)+1e-6))
    V=q.square().sum()/2+(gate*((q@M)*q).sum(-1)).sum()/2
    return t.autograd.grad(V,q,create_graph=True)[0]
def step(z):
    if mode=='sep':
        p,q=z.chunk(2,-1)
        p=p-.025*force(q)
        q=q+.05*p
        return t.cat([p-.025*force(q),q],-1)
    y=z
    for _ in range(8): y=z+.05*field((y+z)/2)
    return y
def run(z,L):
    for i in range(L):z=step(z)
    return z
with open('ham.csv','w',newline='') as f:
 out=csv.writer(f);out.writerow(['model','seed','updates','step_defect','solver_residual','cond16','MSE16','MSE64','train_s'])
 for mode in ('sep','mid'):
  for seed in range(3):
    t.manual_seed(seed)
    M=t.nn.Parameter(.06*t.randn(4,4)); w=t.nn.Parameter(t.randn(4)*.3)
    dec=t.nn.Linear(8,4,bias=False)
    opt=t.optim.Adam([M,w,*dec.parameters()],lr=.04)
    test=t.randn(128,4)
    start=0
    for it in range(41):
        if it%10==0:
            z=t.cat([t.zeros_like(test),test],-1).requires_grad_()
            y=step(z)
            residual=(y-z-.05*field((y+z)/2)).abs().max().item() if mode=='mid' else 0
            jac=t.autograd.functional.jacobian
            A=jac(step,z[0])
            cond=t.linalg.cond(jac(lambda a:run(a,16),z[0])).item()
            err=[]
            for j in range(64):
                z=step(z).detach().requires_grad_()
                if j in [15,63]:err.append((dec(z)-test).square().mean().item())
            out.writerow([mode,seed,it,(A.T@J@A-J).abs().max().item(),residual,cond,*err,start]); f.flush()
        if it==40:break
        now=time.perf_counter()
        x=t.randn(32,4)
        opt.zero_grad()
        loss=(dec(run(t.cat([t.zeros_like(x),x],-1).requires_grad_(),16))-x).square().mean()
        loss.backward()
        opt.step()
        start+=time.perf_counter()-now
