import math
for k,n in [(86,2063),(15,581)]:
 for alpha in (.05,.025):
    lo,hi=0.,1.
    for _ in range(55):
        m=(lo+hi)/2
        prob=sum(math.exp(math.lgamma(n+1)-math.lgamma(i+1)-math.lgamma(n-i+1)+i*math.log(m)+(n-i)*math.log1p(-m)) for i in range(k+1))
        if prob>alpha:lo=m
        else:hi=m
    print(k,n,alpha,hi)
