"""Independent replication of the synthetic query noise test. NumPy only."""
import numpy as np
def norm(x):
    return x/np.linalg.norm(x,axis=1,keepdims=True)
def curve(seed):
    rng=np.random.default_rng(seed)
    d=norm(rng.normal(size=(600,64)))
    q=norm(d+rng.normal(scale=.18,size=d.shape))
    ids=np.r_[0:200,400:600]
    scores=q[ids]@d[ids].T
    out=[]
    for lam in np.arange(11)/10:
        s=scores.copy()
        s[:,200:]*=lam
        hits=s.argmax(axis=1)==np.arange(400)
        out.append([hits[:200].mean(),hits[200:].mean()])
    return np.array(out)
a=curve(157800)
print("original seed, rows lambda 0 to 1, retained/restored",a)
assert np.allclose(a[9],[.99,.95])
v=np.array([curve(i) for i in range(157801,157901)])
print("100 new seeds 157801..157900, paired draws")
for i in (8,9,10):
    r,s=v[:,i].T
    drop=v[:,0,0]-r
    print(i/10,"mean retained/restored",r.mean(),s.mean(),"retained >= .99 and restored >= .95",sum((r>=.99)&(s>=.95)),"retention drop <= 1 pp",sum(drop<=.010000001))
print("paired lambda 1 minus .9 restored mean",np.mean(v[:,10,1]-v[:,9,1]))
