"""Independent spherical-model calculation. Python standard library only.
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

s,rho=D('.65'),D('.85')
caps={}
for d in (64,128,384,768,1536):
    p=exceed(d,s,rho)
    caps[d]=crossing(p)
    print(d,'p',f'{p:.12E}','Ncrit',caps[d],'P(50k,100k,1M)',*[f'{surv(n,p):.12f}' for n in (50000,100000,1000000)])
print('384/128',caps[384]/caps[128])
