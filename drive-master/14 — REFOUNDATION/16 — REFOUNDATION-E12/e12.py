import numpy as np, pandas as pd
from scipy.integrate import solve_ivp
from scipy.stats import spearmanr, chi2, norm
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
# Same synthetic fields as E11; density bins fixed before calculation.
N=65; dx=4.; k=2*np.pi*np.fft.fftfreq(N,dx); K=np.meshgrid(k,k,k,indexing='ij',sparse=True); k2=sum(v*v for v in K); kr=np.sqrt(k2); inv=np.divide(1,k2,out=np.zeros_like(k2),where=k2>0)
bins=[(-.6,-.4),(-.2,0),(0,.2),(.4,.6),(.8,1.)]
rows=[]; checks=[]
for seed in [20261207,20261208,20261209]:
    rng=np.random.default_rng(seed); noise=rng.normal(size=(N,)*3)
    spec=kr/(1+(kr/.15)**2)**2*np.exp(-(kr/.65)**2)
    g=np.fft.ifftn(np.fft.fftn(noise)*np.sqrt(spec)).real; g-=g.mean();g*=1.1/g.std()
    rho=np.exp(g);rho/=rho.mean()
    for kind,base in [('gaussian',g),('lognormal',rho-1)]:
        for R in [4.,8.]:
            d=np.fft.ifftn(np.fft.fftn(base)*np.exp(-k2*R*R/2)).real;d-=d.mean();dk=np.fft.fftn(d);T=np.empty(d.shape+(3,3))
            for i in range(3):
                for j in range(i,3):T[...,i,j]=T[...,j,i]=np.fft.ifftn(dk*K[i]*K[j]*inv).real
            e=np.linalg.eigvalsh(T);q=1.5*np.sum((e-e.mean(axis=-1,keepdims=True))**2,axis=-1); lab=(e>0).sum(-1)
            checks.append(dict(seed=seed,kind=kind,R=R,meanQ=q.mean(),var_delta=d.var(),trace_error=np.max(np.abs(e.sum(-1)-d)),spearman=spearmanr(d.ravel(),q.ravel()).statistic))
            for lo,hi in bins:
                m=(d>=lo)&(d<hi)
                for cl in [-1,0,1,2,3]:
                    m2=m if cl==-1 else m&(lab==cl);v=q[m2]
                    if len(v)<30:continue
                    p10,p50,p90=np.quantile(v,[.1,.5,.9]);rows.append(dict(seed=seed,kind=kind,R=R,delta_lo=lo,delta_hi=hi,web_class=cl,n=len(v),mean_delta=d[m2].mean(),q10=p10,q50=p50,q90=p90,ratio=p90/p10,q50_over_var=p50/d.var()))
r=pd.DataFrame(rows);c=pd.DataFrame(checks);r.to_csv(P/'conditional.csv',index=False);c.to_csv(P/'checks.csv',index=False)
print('all environments, conditional median and ratio (average over three seeds)');print(r.query('web_class==-1 and R==4').groupby(['kind','delta_lo'])[['n','q10','q50','q90','ratio','q50_over_var']].mean().round(5).to_string());print('global Spearman:',c.groupby(['kind','R']).spearman.mean());print('gaussian theoretical median / variance',chi2.ppf(.5,5)/5)
print('matched density class comparison');print(r.query('kind=="lognormal" and R==4 and delta_lo==0.4').groupby('web_class')[['n','mean_delta','q10','q50','q90']].mean().round(5).to_string())
# Equal density patch: harmonic addition Re f(x+iy) with f''(x)=sqrt(A/3)*exp(-x^2/4) along y=0 gives Q=A exp(-x^2/2).
# 1D surrogate, fixed background flat wave operator, not self-consistent GR lens or measured field.
# F=1+eta Q; L=1. Right outgoing solution integrate backward in (u,F u').
Avals=[0.,.39,1.11]; etas=[0.,.1]; ks=[.2,.5,1.,2.,5.]
def scatter(A,eta,k,b=9.,tol=1e-10):
    def F(x):return 1+eta*A*np.exp(-x*x/2)
    def rhs(x,v):return [v[1]/F(x),-k*k*F(x)*v[0]]
    v0=np.exp(1j*k*b)*np.array([1,1j*k]);v=solve_ivp(rhs,(b,-b),v0,method='DOP853',rtol=tol,atol=tol*.1).y[:,-1]
    ai=.5*(v[0]+v[1]/(1j*k*F(-b)))*np.exp(1j*k*b);ar=.5*(v[0]-v[1]/(1j*k*F(-b)))*np.exp(-1j*k*b)
    rr=abs(ar/ai)**2;tt=abs(1/ai)**2
    born=2*np.pi*(eta*A)**2*k*k*np.exp(-4*k*k)
    return rr,tt,np.angle(1/ai),abs(rr+tt-1),born
out=[]
for A in Avals:
 for eta in etas:
  for k in ks:
   rr,tt,phase,flux,born=scatter(A,eta,k); rr2,tt2,*_=scatter(A,eta,k,b=12.,tol=1e-12);out.append(dict(delta=.6,Qpeak=A,eta=eta,kL=k,reflection=rr,transmission=tt,phase_rad=phase,flux_error=flux,born=born,refine_error=abs(rr-rr2)))
w=pd.DataFrame(out);w.to_csv(P/'scattering.csv',index=False);print('scattering eta=.1');print(w.query('eta==.1')[['Qpeak','kL','reflection','phase_rad','born']].to_string(index=False));print('max errors',w[['flux_error','refine_error']].max().to_dict());print('max null reflection',w.query('eta==0 or Qpeak==0').reflection.max())
# Published SDSS summary only, not raw data. Residual slope mock/data definition see arXiv v2 §4.1.
m=.69;se=.30;pd.DataFrame([dict(m=m,se=se,z=m/se,p_two_sided=2*norm.sf(m/se),ci95_low=m-1.959964*se,ci95_high=m+1.959964*se)]).to_csv(P/'sdss_summary.csv',index=False);print('SDSS slope diagnostic',m/se,2*norm.sf(m/se),m-1.959964*se,m+1.959964*se)
fig,ax=plt.subplots(figsize=(8,4.8));a=r.query('web_class==-1 and R==4').groupby(['kind','delta_lo'])[['q10','q50','q90']].mean().reset_index()
for kind in ['gaussian','lognormal']:
 b=a[a.kind==kind];x=b.delta_lo+.1;ax.errorbar(x,b.q50,yerr=[b.q50-b.q10,b.q90-b.q50],marker='o',capsize=3,label=kind)
ax.set(xlabel='Density contrast (bin center)',ylabel='Q (median and 10–90 percentiles)',title='E12 — synthetic conditional tidal intensity, R=4 Mpc/h');ax.legend();fig.tight_layout();fig.savefig(P/'conditional.png',dpi=150)
