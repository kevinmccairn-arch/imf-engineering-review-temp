"""Independent Round 109 phase pilot. Run with NumPy."""
import math
import numpy as np
def phase(seed,first,second,tau):
    g=np.random.default_rng(seed)
    due={}
    last={}
    bins=np.zeros((16,4))
    touched=np.zeros(16)
    a=b=c=0.
    loss=[[],[]]
    disc=math.exp(-1/250)
    for t in range(3000):
        a*=disc
        b*=disc
        c*=disc
        if t in due:
            f,ts,y,old,k,s,u,d=due.pop(t)
            if k>=0:
                agreement=(2*y-1)*(2*old-1)
                bins[k,2:]*=math.exp(-(t-touched[k])/tau)
                touched[k]=t
                bins[k]+=[agreement,1,agreement,1]
                a+=(d-y)**2-(s-y)**2
                b+=(d-y)**2-(u-y)**2
                c+=(d-y)**2-.25
            last[f]=(ts,y)
        rare=int(g.random()<.1)
        f=int(g.integers(50))+50*rare
        flip=t//first if t<1500 else (t-1500)//second
        y=int((f%50<25)^bool(flip%2))
        old,k,s,u,d=.5,-1,.5,.5,.5
        if f in last:
            ts,old=last[f]
            age=t-ts
            k=min(15,age//100)
            r,n,h,m=bins[k]
            w=math.exp(-(t-touched[k])/tau)
            s+=(old-.5)*r/(8+n)
            u+=(old-.5)*h*w/(8+m*w)
            d+=(old-.5)*math.exp(-age/250)
        if t>=1500:
            def blend(v,score):
                return (v*math.exp(score)+d+.5*math.exp(c))/(1+math.exp(score)+math.exp(c))
            loss[rare].append([(p-y)**2 for p in (d,blend(s,a),blend(u,b),u)])
        if g.random()<.25:
            due[t+100]=(f,t,y,old,k,s,u,d)
    return np.array([np.mean(v,0) for v in loss])

for pair in [(250,100000),(100000,250),(750,250),(250,750)]:
    for tau in [75,150,250,500]:
        z=np.array([phase(seed,*pair,tau) for seed in range(110400,110450)])
        print(pair,tau,"hot/rare decay, original bins, discounted blend, signed",z.mean(0).round(5))
