import numpy as np
rng=np.random.default_rng(29)
errs=[]
for i in range(10000):
 w,v=rng.normal(size=(2,12))
 t=w@v
 r=np.linalg.norm(w)*np.linalg.norm(v)
 high=(np.sqrt(max(0,r*r+4*(1+t)))+r)/2
 low=abs(1+t)/high
 errs.append(max(abs(np.linalg.svd(np.eye(12)+np.outer(w,v),compute_uv=False)-np.r_[high,np.ones(10),low])))
print('largest SV error',max(errs))
x=np.linspace(0,2,2001)
def rational(a,b):
 return 2*np.arctan2(x/2+b*x**3,1-a*x*x)
def comp(a):
 return 4*np.arctan(a*x/2)+2*np.arctan((1-2*a)*x/2)
def cost(y):return max(abs(y-x))
def opt(fn,start):
 p=np.array(start); h=.02
 import itertools
 dirs=np.array(list(itertools.product(range(-1,2),repeat=len(p))))
 for _ in range(500):
    new=min(p+h*dirs,key=lambda q:cost(fn(*q)))
    if (new==p).all():h/=2
    p=new
    if h<1e-12:break
 return p
# optimize the phase at x=1 and x=2 as two independent parameters
def params(u,v):
 t=np.tan((np.array([1.,2.])+[u,v])/2)
 return np.linalg.solve([[t[0],1],[4*t[1],8]],t-[.5,1])
a,b=params(*opt(lambda u,v:rational(*params(u,v)),[0.,0.]))
c,=opt(comp,[1.35])
print('coefficients',a,b,c)
x=np.linspace(0,2,200001)
for y in (rational(0,0),rational(1/12,0),rational(.1,-1/120),rational(a,b),comp(1/(2-2**(1/3))),comp(c)):
 print(cost(y),x[np.argmax(abs(y-x))])
