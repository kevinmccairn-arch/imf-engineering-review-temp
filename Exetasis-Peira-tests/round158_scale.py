"""Round 158 item 8, independent NumPy comparison of dot product and cosine."""
import numpy as np
def norm(x):
    return x/np.linalg.norm(x,axis=1,keepdims=True)
def run(seed):
    rng=np.random.default_rng(seed)
    D=norm(rng.normal(size=(600,64)))
    Q=norm(D+rng.normal(scale=.18,size=D.shape))
    ids=np.r_[0:200,400:600]
    base=D[ids]
    q=Q[ids]
    baseline=np.argmax(q@base.T,axis=1)
    results=[]
    for lam in (.5,.8,.9,1.):
        merged=base.copy()
        merged[200:]*=lam
        dot=np.argmax(q@merged.T,axis=1)
        cosine=np.argmax(q@norm(merged).T,axis=1)
        assert np.array_equal(cosine,baseline)
        assert np.array_equal(dot,np.argmax((q@base.T)*np.repeat([1.,lam],200),axis=1))
        hits=dot==np.arange(400)
        results.append([hits[:200].mean(),hits[200:].mean(),sum(dot!=baseline)])
    return np.array(results)
r=run(158800)
print("original seed, rows .5 .8 .9 1, dot retained, restored, changed winners",r)
assert np.allclose(r[2,:2],[.995,.96])
runs=np.array([run(seed) for seed in range(158801,158901)])
print("100 fresh seeds; mean retained, restored, changed winners per 400",runs.mean(axis=0))
print("cosine winner changes vs full restoration across 100 seeds and three reduced strengths: 0/120000")
