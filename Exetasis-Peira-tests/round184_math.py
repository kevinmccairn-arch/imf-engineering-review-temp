"""Independent spherical-model calculation. NumPy for mask replay.
Use the integer beta / binomial identity and an integer threshold search.
"""
from decimal import Decimal as D, getcontext
from math import comb
getcontext().prec=85

def exceed(d,s,rho):
    assert d%2==0 and d>=4 and abs(s)<1 and abs(rho)<1
    z=s*(1-rho)/((1-rho*rho)*(1-s*s)).sqrt()
    if abs(z)>=1: return D(z<0)
    x=(1+z)/2
    a=(d-2)//2
    n=2*a-1
    return sum(comb(n,i)*x**i*(1-x)**(n-i) for i in range(a))

def surv(n,p):
    q=1-p
    return q**(n-2)*(q*q+n*p*q+comb(n,2)*p*p)

def crossing(p):
    lo,hi=2,4
    while surv(hi,p)>=D('.4'): hi*=2
    while hi-lo>1:
        m=(lo+hi)//2
        if surv(m,p)<D('.4'): hi=m
        else: lo=m
    assert surv(hi-1,p)>=D('.4')>surv(hi,p)
    return hi


for d in [64,128,384]:
    print('first crossing',d,crossing(exceed(d,D('.65'),D('.85'))))
for s,rho,N in [('0.65','0.85',999999),('0.50','0.87',15000)]:
    p=exceed(384,D(s),D(rho))
    print('s,rho,N',s,rho,N,'p, iid, triples, one cluster',*[float(x) for x in (p,surv(N,p),(1-p)**(N//3),1-p)])
for s,spec in [('.585',[(40000,'.78'),(10000,'.88')]),('.605',[(30000,'.75'),(15000,'.86'),(5000,'.9')]),('.595',[(25000,'.8'),(4000,'.91')]),('.625',[(50000,'.75'),(3000,'.92')])]:
    a=[D(1),D(0),D(0)]
    for n,rho in spec:
        p=exceed(384,D(s),D(rho))
        b=[comb(n,i)*p**i*(1-p)**(n-i) for i in range(3)]
        a=[sum(a[j-i]*b[i] for i in range(j+1)) for j in range(3)]
    print('independent mixture',s,float(sum(a)))

import numpy as np
rng=np.random.default_rng(18410)
w=1.0/np.arange(1,26,dtype=float)**1.1
seq=rng.choice(25,size=160,p=w/w.sum())
sizes=[int((rng.random(50000)<.25).sum())*384*4 for _ in range(25)]
print('M6 minimum threshold MiB',6*min(sizes)/2**20)
for budget in [16,32,64,128]:
    seen=set()
    count=0
    for i in seq:
        count+=int(i in seen and 6*sizes[i]<=budget*2**20)
        seen.add(i)
    print(budget,'M6 compact sessions',count,'of',len(seq))
gap=283.63+275.56+287.53-150.24-169.68-209.95
print('same-path timing gap',round(gap,2),'fraction',gap/(1252.42-900.95))
