"""Post-hoc analytic linear-spectrum diagnostic; no extra PM simulations."""
import csv
import numpy as np
from scipy.integrate import quad
from cpc0102 import shape,norm,cut,kernel,OUT
rows=[]
for R in [8.,16.]:
    full=quad(lambda k:k*k*norm*shape(k)*np.exp(-R*R*k*k)/(2*np.pi**2),0,cut,epsabs=1e-12)[0]
    for L,N in [(100.,32),(200.,64),(300.,96)]:
        k,k2,_=kernel(N,L); km=np.sqrt(k2);power=norm*shape(km)*np.exp(-R*R*k2);power[km>=cut]=0;power[0,0,0]=0
        w=np.full(N//2+1,2.);w[0]=w[-1]=1
        var=(power*w[None,None,:]).sum()/L**3
        long=quad(lambda k:k*k*norm*shape(k)*np.exp(-R*R*k*k)/(2*np.pi**2),0,2*np.pi/L,epsabs=1e-12)[0]
        rows.append(dict(L=L,N=N,R=R,sigma_discrete=np.sqrt(var),sigma_continuous=np.sqrt(full),missing_long_fraction=long/full))
with (OUT/'linear_volume.csv').open('w') as f:
    w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
print(rows)
