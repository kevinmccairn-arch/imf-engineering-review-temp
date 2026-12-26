"""Synthetic checks for Round 48. Python 3 standard library only."""
from math import sqrt, isclose
from random import Random

def choose(a0,b0,a1,b1,eps,eta):
    # Nonnegative limits. If b1 vanishes, the Q1 displacement is identically zero.
    cap = 1.0
    if b1 > 0:
        h = sqrt(a1*a1+b1*eps)
        root = eps/(h+a1) if a1>0 else (h-a1)/b1
        cap = min(cap,root,sqrt(eta/b1))
    return min(cap,max(0.,-a0/b0)) if b0>0 else 0.

def validate(a,b,c,d,e,f):
    x=choose(a,b,c,d,e,f)
    gain=lambda t: -(2*a*t+b*t*t)
    safe=lambda t: 2*c*t+d*t*t<=e+1e-12 and d*t*t<=f+1e-12
    assert 0<=x<=1 and safe(x)
    assert gain(x)+1e-9>=max(gain(t) for i in range(1001) if safe(t:=i/1000))
    return x

if __name__=='__main__':
    cases=[(-1,1,0,0,0,0), (0,0,0,0,0,0), (1,1,1,1,1,1),
           (-1,1,1,1,0,1),(-1,1,-.2,1,0,1),(-1,1,0,1,0,1),
           (-1,1,0,.25,.04,.01),(-.25,1,0,0,0,0)]
    for args,want in zip(cases,[1,0,0,0,.4,0,.2,.25]):
        assert isclose(validate(*args),want,abs_tol=1e-12)
    rng=Random(48)
    for _ in range(1000):
        validate(rng.uniform(-2,2),rng.random(),rng.uniform(-2,2),rng.random(),rng.random(),rng.random())
    print('Passed 8 boundary cases and 1000 randomized comparisons against a 1001-point grid.')
    for x in [0,.1,.2,.4,1.]:
        print('lambda %.1f  Q0 gain %.4f  Q1 excess MSE and displacement %.4f'%(x,2*x-x*x,.25*x*x))
