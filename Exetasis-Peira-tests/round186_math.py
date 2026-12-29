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




def grouped(n,g,p,k):
    m,r=divmod(n,g)
    q=1-p
    return sum(comb(m,i)*p**i*q**(m-i)*(q if i*g+r>=k else 1)
               for i in range(min(m,(k-1)//g)+1))
p=exceed(384,D('.65'),D('.85'))
for k in [1,3,5,10]:
    vals=[grouped(1000000,g,p,k) for g in range(1,k+1)]
    print('k,first worst g,survival',k,1+vals.index(min(vals)),float(min(vals)))
for n in [999999,9999999]:
    print('N, Np, top3 g1 g2 g3',n,float(n*p),*[float(grouped(n,g,p,3)) for g in (1,2,3)])
from math import sqrt,erfc
s=.63
rho=.85
z=s*(1-rho)/sqrt((1-rho**2)*(1-s**2))
print('eta=0 spherical vs Gaussian p',float(exceed(384,D('.63'),D('.85'))),erfc(z*sqrt(382/2))/2)
import numpy as np
from collections import OrderedDict
rng=np.random.default_rng(18610)
w=1/np.arange(1,26,dtype=float)**1.1
seq=rng.choice(25,size=200,p=w/w.sum())
sizes=[int((rng.random(50000)<.25).sum())*384*4 for _ in range(25)]
for mb in [128,192,256]:
    for mult in [6]:
        seen=set()
        lru=OrderedDict()
        hits=builds=0
        for i in seq:
            if i in seen and mult*sizes[i]<=mb*2**20:
                if i in lru:
                    hits+=1
                    lru.move_to_end(i)
                else:
                    builds+=1
                    while sum(lru.values())+sizes[i]>mb*2**20:
                        lru.popitem(last=False)
                    lru[i]=sizes[i]
            seen.add(i)
        print(mb,mult,'AVX, builds, hits',200-hits-builds,builds,hits)
# Locate a sign change using complete triplets only.
lo,hi=333333,3333333
while hi-lo>1:
    mid=(hi+lo)//2
    n=3*mid
    if grouped(n,1,p,3)>grouped(n,3,p,3):
        lo=mid
    else:
        hi=mid
for n in [3*lo,3*hi]:
    print('N, Np, S1-S3',n,float(n*p),float(grouped(n,1,p,3)-grouped(n,3,p,3)))
