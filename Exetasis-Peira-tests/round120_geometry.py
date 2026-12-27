"""Round 120 geometry control. NumPy only. FP64 dot products."""
import numpy as np
def unit(x):
    return x/np.linalg.norm(x,axis=-1,keepdims=True)
rng=np.random.default_rng(120200)
N,d,k=10000,384,64
a=np.repeat(np.arange(k),157)[:N]
centers=unit(rng.normal(size=(k,d)))
noise=rng.normal(size=(N,d))
cq=centers[rng.integers(0,k,size=100)]
qn=rng.normal(size=cq.shape)
for sigma in [.1,.05,.04,.03,.025,.02,.01]:
    D=unit(centers[a]+sigma*noise)
    Q=unit(cq+sigma*qn)
    exact=Q@D.T
    mu=np.array([D[a==j].mean(0) for j in range(k)])
    radius=np.maximum.reduceat(np.linalg.norm(D-mu[a],axis=1),np.arange(0,N,157))
    z=unit(mu)
    cosine=np.minimum.reduceat((D*z[a]).sum(1),np.arange(0,N,157))
    dot=Q@z.T
    cap=np.where(dot>=cosine,1.,dot*cosine+np.sqrt(np.maximum(0,(1-dot**2)*(1-cosine**2))))
    for name,B in [('ball',Q@mu.T+radius),('cap',cap)]:
        B=B+1e-6
        assert np.all(B[:,a]>=exact)
        # With descending upper bounds, tiles below the true maximum can be skipped.
        skip=B<exact.max(1)[:,None]
        assert np.all(np.argmax(np.where(skip[:,a],-np.inf,exact),1)==exact.argmax(1))
        print('sigma',sigma,name,'skippable fraction',round(skip.mean(),5))
