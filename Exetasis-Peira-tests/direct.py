import torch as t
from clutch.symplectic_clutch import SymplecticCayleyClutch
t.set_num_threads(1)
t.set_grad_enabled(False)
import numpy as np, csv, time, pathlib
B=128
with open('direct.csv','w',newline='') as f:
 out=csv.writer(f)
 out.writerow(['model','seed','noise','steps','mse','cosine','min_sv','max_sv','condition','gate'])
 for seed in range(3):
  for model in ['adaptive']:
   path=pathlib.Path(model+str(seed)+'.npz')
   while not path.exists(): time.sleep(1)
   time.sleep(.2)
   d=dict(np.load(path))
   cell=SymplecticCayleyClutch(8,4,per_token_gate=False).double().eval()
   cell.load_state_dict({k:t.as_tensor(d[k]) for k in cell.state_dict()})
   x=d['x']
   a,b,c,P=d['a_high'],d['a_low'],d['c_coupling'],d['proj.weight']
   A=np.block([[(a-a.T)/2,np.zeros((8,4))],[np.zeros((4,8)),(b-b.T)/2]])*d['dt']/2
   R=np.block([[np.zeros((8,8)),-c.T],[c,np.zeros((4,4))]])*d['dt']/2
   I=np.eye(12)
   for noise in (0,.001):
    rng=np.random.default_rng(456)
    Z=np.column_stack((np.zeros((B,8)),x))
    # Four exact signal tangent directions, varying one sample through shared gate
    T=np.zeros((B,12,4)); T[0,8:]=np.eye(4)
    for j in range(1,65537):
        if noise: Z[:,:8]+=rng.normal(0,noise,(B,8))
        if model=='adaptive':
            r=Z[:,:8]@P.T
            l=Z[:,8:]
            nr=np.maximum(1e-8,np.sqrt((r*r).sum(1,keepdims=True)))
            nl=np.maximum(1e-8,np.sqrt((l*l).sum(1,keepdims=True)))
            u,v=r/nr,l/nl
            co=(u*v).sum(1,keepdims=True)
            g=1/(1+np.exp((d['gamma']-co)/.25))
            k=g.mean()
            grad=np.concatenate((((v-u*co)/nr)@P,(u-v*co)/nl),1)*(g*(1-g)/(.25*B))
            dk=np.einsum('bi,bij->j',grad,T)
        else: k=.5
        if j==1 or model=='adaptive':
            inv=np.linalg.solve(I-A-k*R,I)
            C=2*inv-I
            D=2*inv@R@inv
        T=C@T
        if model=='adaptive': T+=(Z@D.T)[:,:,None]*dk
        h,l,gate=cell(t.from_numpy(Z[:,:8]),t.from_numpy(Z[:,8:]))
        assert abs(gate.item()-k)<1e-12
        Z=t.cat([h,l],1).numpy()
        if j in (64,256,1024,4096,16384,65536):
            if model=='adaptive' and not noise and j==64:
                np.testing.assert_allclose(Z,d['test'],atol=1e-10,rtol=1e-10)
            pred=Z@d['decoder'].T
            sv=np.linalg.svd(T.reshape(-1,4),compute_uv=False)
            cos=((pred*x).sum(1)/np.linalg.norm(pred,axis=1)/np.linalg.norm(x,axis=1)).mean()
            out.writerow([model,seed,noise,j,np.mean((pred-x)**2),cos,sv[-1],sv[0],sv[0]/sv[-1],k])
            f.flush()
    print(model,seed,noise,flush=True)
