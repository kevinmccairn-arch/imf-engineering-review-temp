"""NumPy pilot. Known equal clusters, FP64, exact winner used for diagnostics."""
import numpy as np
def unit(x):
    return x/np.linalg.norm(x,axis=-1,keepdims=True)
d,k,b=384,64,64
for r in [.6,.8,1.]:
    out=[]
    for seed in range(10):
        g=np.random.default_rng(122000+seed)
        centers=unit(g.normal(size=(k,d)))
        D=unit(centers[:,None,:]+(r/np.sqrt(d))*g.normal(size=(k,b,d)))
        mu=unit(D.mean(1))
        c=(D*mu[:,None,:]).sum(2).min(1)
        noise=g.normal(size=(k,d))/np.sqrt(d)
        Q=np.vstack([unit(centers+rq*noise) for rq in [0.,r,1.5]]+[unit(noise)])
        t=Q@mu.T
        bound=np.where(t>=c,1.,t*c+np.sqrt(np.maximum(0,(1-t*t)*(1-c*c))))+1e-6
        scores=(Q@D.reshape(-1,d).T).reshape(len(Q),k,b).max(2)
        assert (scores<=bound).all()
        out.append((bound<scores.max(1,keepdims=True)).reshape(4,k,k).mean((1,2)))
    print('r',r,'skip mean (center,matched,rq=1.5,independent)',np.round(np.mean(out,axis=0),5))
print('matched limiting crossover',np.sqrt((np.sqrt(5)-1)/2))
