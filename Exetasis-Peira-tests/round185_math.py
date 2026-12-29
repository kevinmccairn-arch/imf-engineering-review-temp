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



for s,n in [('.65',999999),('.63',99999)]:
    p=exceed(384,D(s),D('.85'))
    for g in [1,3,n]:
        m=n//g
        print(s,n,g,float(sum(comb(m,i)*p**i*(1-p)**(m-i) for i in range(2//g+1))))
import numpy as np
from collections import OrderedDict
rng=np.random.default_rng(18510)
w=1/np.arange(1,26,dtype=float)**1.1
seq=rng.choice(25,size=200,p=w/w.sum())
sizes=[int((rng.random(50000)<.25).sum())*384*4 for _ in range(25)]
for mb in [32,64,128]:
    for mult in [4,6]:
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
