import numpy as np, csv, hashlib, json
from pathlib import Path
p=Path(__file__).resolve().parent; p.mkdir(exist_ok=True)
rng=np.random.default_rng(20261209)
n=17
k=np.fft.fftfreq(n); K=np.meshgrid(k,k,k,indexing='ij'); k2=sum(v*v for v in K); k2[0,0,0]=1
def field(d):
    d=d-d.mean()
    f=np.fft.fftn(d)
    s=np.stack([np.fft.ifftn((K[i]*K[j]/k2-(i==j)/3)*f).real for i in range(3) for j in range(3)],axis=-1).reshape(d.shape+(3,3))
    return d,s
d,s=field(rng.normal(size=(n,)*3)); e,t=field(rng.normal(size=(n,)*3))
q=lambda a:1.5*np.sum(a*a,axis=(-2,-1))
corr=lambda a,b:np.sum(a*b)/np.sqrt(np.sum(a*a)*np.sum(b*b))
_, st=field(d+e)
A=np.diag([1.,-1.,0]); B=np.array([[0,1.,0],[1.,0,0],[0,0,0]])
C=A@B-B@A
j=np.array([(A@B)[1,2]-(A@B)[2,1],(A@B)[2,0]-(A@B)[0,2],(A@B)[0,1]-(A@B)[1,0]])
checks=[
('trace_max',np.max(abs(np.trace(s,axis1=-2,axis2=-1))),0,1e-12),
('parseval_abs',abs(q(s).mean()-d.var()),0,1e-12),
('cross_parseval_abs',abs(1.5*np.mean(np.sum(s*t,axis=(-2,-1)))-np.mean(d*e)),0,1e-12),
('linear_split_max',np.max(abs(st-s-t)),0,1e-12),
('quadratic_split_max',np.max(abs(q(st)-q(s)-q(t)-3*np.sum(s*t,axis=(-2,-1)))),0,1e-12),
('linear_growth_corr',corr(s,3*s),1,1e-12),
('reversal_corr',corr(s,-s),-1,1e-12),
('commutator_norm_identity',np.sum(C*C)-2*np.dot(j,j),0,1e-12)]
with (p/'checks.csv').open('w') as f:
    w=csv.writer(f);w.writerow(['check','measured','expected','abs_tolerance','pass']);w.writerows([(a,float(b),c,d,abs(b-c)<=d) for a,b,c,d in checks])
print((p/'checks.csv').read_text())