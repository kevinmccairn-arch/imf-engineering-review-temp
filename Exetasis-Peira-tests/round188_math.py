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

def ratio(x,k):
    term=total=D(1)
    for j in range(1,k):
        term*=x/j
        total+=term
    return total*(-x*(k-1)/k).exp()
for k in (3,32,512,2048,8192,16384):
    lo,hi=D(1),D(2*k)
    assert ratio(lo,k)>1>ratio(hi,k)
    for _ in range(65):
        x=(lo+hi)/2
        if ratio(x,k)>1: lo=x
        else: hi=x
    print('k, root, survival, scaled shift',k,float(x),float((-x/k).exp()),float((x-k)/D(k).sqrt()))

from math import exp
import json, subprocess,sys
def upper(h,n):
    lo,hi=0.,1.
    for _ in range(60):
        u=(lo+hi)/2
        if sum(comb(n,j)*u**j*(1-u)**(n-j) for j in range(h+1))>.05: lo=u
        else: hi=u
    return hi
def data(name):
    return json.loads(subprocess.check_output(['git','-C',sys.argv[1],'show','ecafa9f7575cb7983dff0974dedf2fe01bd550f1:runs_v3/research_round188_'+name+'/results.json']))
rows=data('part4')['item11_arguana_p9_10seed']['per_seed']
for row in rows:
    u=upper(row['lost'],row['n_base'])
    print(row['seed'],row['lost'],row['n_base'],u)
    assert abs(u-row['ub95'])<.0000051
a=[D(1),D(0),D(0)]
for n,rho in [(30000,'.72'),(15000,'.84'),(5000,'.90')]:
    p=exceed(384,D('.62'),D(rho))
    b=[comb(n,i)*p**i*(1-p)**(n-i) for i in range(3)]
    a=[sum(a[j-i]*b[i] for i in range(j+1)) for j in range(3)]
print('single axis mixture',float(sum(a)))
mu=1.5/2.1
print('compound Poisson sizes 1,2,5',exp(-mu)*(1+.8*mu+(.5*mu)**2/2),'triplets',exp(-.5))
