import torch as t, time, numpy as np
from clutch.symplectic_clutch import SymplecticCayleyClutch
t.set_num_threads(1)
for seed in range(3):
 for fixed in (False,True):
    t.manual_seed(seed)
    cell=SymplecticCayleyClutch(8,4,per_token_gate=False).double()
    dec=t.nn.Linear(12,4,bias=False).double()
    opt=t.optim.Adam([*dec.parameters(),*cell.parameters()],lr=.02)
    start=time.perf_counter()
    for i in range(200):
        x=t.randn(64,4,dtype=t.double)
        opt.zero_grad()
        h=t.zeros(64,8,dtype=t.double)
        l=x
        if fixed:
            z=t.cat((h,l),1)
            a,b,c=cell.a_high,cell.a_low,cell.c_coupling
            om=t.cat((t.cat((a-a.T,-c.T),1),t.cat((c,b-b.T),1)),0)*.5
            eye=t.eye(12,dtype=t.double)
            C=t.linalg.solve(eye-cell.dt*om/2,eye+cell.dt*om/2)
            for _ in range(64): z=z@C.T
        else:
            for _ in range(64): h,l,_=cell(h,l)
            z=t.cat((h,l),1)
        loss=(dec(z)-x).square().mean()
        loss.backward()
        opt.step()
    with t.no_grad():
        x=t.randn(128,4,dtype=t.double,generator=t.Generator().manual_seed(999))
        h=t.zeros(128,8,dtype=t.double)
        l=x
        for _ in range(64): h,l,_=cell(h,l)
        test=t.cat((h,l),1)
        name=('orth' if fixed else 'adaptive')+str(seed)
        np.savez(name+'.npz',**{k:v.numpy() for k,v in cell.state_dict().items()},decoder=dec.weight.numpy(),dt=cell.dt.item(),x=x.numpy(),test=test.numpy())
        print(name,loss.item(),time.perf_counter()-start,flush=True)
