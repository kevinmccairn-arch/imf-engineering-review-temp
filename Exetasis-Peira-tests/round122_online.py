"""NumPy FP64 online pruning pilot. Known clusters. Two BLAS threads."""
import numpy as np,time
def unit(x):
    return x/np.linalg.norm(x,axis=-1,keepdims=True)
k,b,d=64,64,384
for r,s in [(.5,.5),(.786,.786),(.9,1.5)]:
    rows=[]
    for seed in range(20):
        g=np.random.default_rng(123000+seed)
        centers=unit(g.normal(size=(k,d)))
        D=unit(centers[:,None,:]+r*g.normal(size=(k,b,d))/np.sqrt(d))
        Q=unit(centers+s*g.normal(size=(k,d))/np.sqrt(d))
        axes=unit(D.mean(1))
        c=(D*axes[:,None,:]).sum(2).min(1)
        def search():
            t=Q@axes.T
            bounds=np.where(t>=c,1.,t*c+np.sqrt(np.maximum(0,(1-t*t)*(1-c*c))))+1e-6
            result=[]
            visits=0
            for q,u in zip(Q,bounds):
                best=-np.inf
                winner=-1
                for j in np.argsort(-u):
                    if u[j]<best: break
                    visits+=1
                    scores=D[j]@q
                    h=scores.argmax()
                    if scores[h]>best or (scores[h]==best and j*b+h<winner):
                        best,winner=scores[h],j*b+h
                result.append(winner)
            return np.array(result),visits
        def full():
            return (Q@D.reshape(-1,d).T).argmax(1)
        def timed(fn):
            start=time.perf_counter()
            result=fn()
            return result,1000*(time.perf_counter()-start)
        if seed%2: (got,v),ms=timed(search)
        exact,ref=timed(full)
        if not seed%2: (got,v),ms=timed(search)
        assert np.array_equal(got,exact)
        rows.append([1-v/k**2,ms,ref])
    a=np.array(rows)
    print('r,s',r,s,'agree 1280/1280 mean skipped',round(a[:,0].mean(),5),'median batch ms online/full',np.median(a[:,1:],axis=0).round(3))
