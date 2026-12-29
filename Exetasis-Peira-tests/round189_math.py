"""Round 189 exact spherical tail via integer beta identity, independent groups."""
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
    for n,rho,axis in [(30000,'.72',s),(15000,'.84',g*s),(5000,'.90',g*s)]:
        p=tail(axis,D(rho),s)
        b=[comb(n,i)*(p**i if i else D(1))*(1-p)**(n-i) for i in range(3)]
        a=[sum(a[j-i]*b[i] for i in range(j+1)) for j in range(3)]
    return sum(a)
for g in map(D,['0','.5','.8','.95','.975','.99','.995','1']):
    y=survival(g,D('.62'))
    print('gamma',g,'survival',float(y),'failures per 250',float(250*(1-y)))
for target in map(D,['.2','.4','.8']):
    lo,hi=D('.3'),D('.8')
    for _ in range(30):
        s=(lo+hi)/2
        if survival(D('.99'),s)<target: lo=s
        else: hi=s
    print('gamma=.99 target',target,'s',float(s),'survival',float(survival(D('.99'),s)))
