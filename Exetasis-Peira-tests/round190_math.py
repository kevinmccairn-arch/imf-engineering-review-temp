"""Round 190 exact spherical tail via integer beta identity, independent groups."""
from decimal import Decimal as D, getcontext
from math import comb
getcontext().prec=65
def tail(a,r,s):
    z=(s-r*a)/((1-r*r)*(1-a*a)).sqrt()
    if abs(z)>=1: return D(z<0)
    x=(1+z)/2
    return sum(comb(381,i)*x**i*(1-x)**(381-i) for i in range(191))
def survival(g,s):
    a=[D(1),D(0),D(0)]
    for n,rho,axis in [(30000,'.72',s),(15000,'.88',g*s),(5000,'.93',g*s)]:
        p=tail(axis,D(rho),s)
        b=[comb(n,i)*(p**i if i else D(1))*(1-p)**(n-i) for i in range(3)]
        a=[sum(a[j-i]*b[i] for i in range(j+1)) for j in range(3)]
    return sum(a)

for target,gamma,emp in [('.20','.994613','.185'),('.40','.992145','.4025'),('.80','.986902','.79')]:
    lo,hi=D('.90'),D(1)
    for _ in range(36):
        mid=(lo+hi)/2
        if survival(mid,D('.62'))>D(target): lo=mid
        else: hi=mid
    predicted=survival(D(gamma),D('.62'))
    assert abs(predicted-D(target))<D('.0001')
    print('target',target,'solved gamma',float(mid),'at published gamma',float(predicted),'observed',emp)
