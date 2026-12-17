from pathlib import Path
import numpy as np
import pandas as pd
from scipy.integrate import cumulative_trapezoid, quad
from scipy.optimize import minimize_scalar, brentq
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
params=[('10-20',-.56,.75,3.48,8.28),('20-30',-.87,.79,2.06,8.90),('30-60',-1.,.89,1.43,6.38)]
pd.DataFrame(params,columns=['Rv_hinv_Mpc','delta_c','rs_over_Rv','alpha','beta']).to_csv(P/'des_y1_fig8_parameters.csv',index=False)
def profile(x,p):
    _,d,s,a,b=p
    return d*(1-(x/s)**a)/(1+x**b)
def calc(n,p):
    x=np.linspace(0,5,n); d=profile(x,p)
    avg=np.empty_like(x);avg[0]=d[0];avg[1:]=3*cumulative_trapezoid(d*x*x,x,initial=0)[1:]/x[1:]**3
    # Near origin integrate with Gauss-Legendre in rescaled coordinates to avoid cancellation on sparse grids.
    nodes,weights=np.polynomial.legendre.leggauss(48);u=(nodes+1)/2;w=weights/2
    avg=3*np.sum(profile(x[:,None]*u[None,:],p)*u[None,:]**2*w[None,:],axis=1)
    q=avg-d;W=q*q;grad=np.gradient(W,x,edge_order=2)
    return x,d,avg,q,W,grad
rows=[]; frames=[]; checks=[]; ext=[]
for p in params:
    x,d,avg,q,W,g=calc(20001,p); idx=np.argmax(W); j=np.argmax(abs(g)); k=np.argmax(d)
    i05=np.argmin(abs(x-.5));i1=np.argmin(abs(x-1));i2=np.argmin(abs(x-2));
    rows.append(dict(sample=p[0],x_density_peak=x[k],delta_peak=d[k],x_W_peak=x[idx],W_peak=W[idx],x_abs_gradW_peak=x[j],abs_gradW_peak=abs(g[j]),W_at_0p5=W[i05],W_at_1=W[i1],W_at_2=W[i2],delta_at_W_peak=d[idx],avgdelta_at_W_peak=avg[idx]))
    frames.append(pd.DataFrame(dict(sample=p[0],x=x[::20],delta=d[::20],delta_enclosed=avg[::20],Q=q[::20],W_hat=W[::20],dW_hat_dx=g[::20])))
    xf,df,af,qf,Wf,gf=calc(40001,p)
    vals=[.1,.5,1,2,5]
    maxerr=max(abs(3*quad(lambda u:profile(v*u,p)*u*u,0,1,epsabs=1e-12)[0]-af[np.argmin(abs(xf-v))]) for v in vals)
    checks.append(dict(sample=p[0],peak_W_grid_shift=abs(x[idx]-xf[np.argmax(Wf)]),peak_grad_grid_shift=abs(x[j]-xf[np.argmax(abs(gf))]),quadrature_max_error=maxerr))
    for t in [0,.1,.3,1.]:
        for v in [0,.5,1,2]:
            qi=q[np.argmin(abs(x-v))]; # external axial tide in same normalization; cross term P2(cos angle)
            ww=lambda mu: qi*qi+t*t+2*qi*t*(3*mu*mu-1)/2
            ext.append(dict(sample=p[0],t=t,x=v,W_mean=qi*qi+t*t,W_min=min(ww(0),ww(1)),W_max=max(ww(0),ww(1))))
summary=pd.DataFrame(rows);summary.to_csv(P/'summary.csv',index=False);pd.concat(frames).to_csv(P/'profiles.csv',index=False);pd.DataFrame(checks).to_csv(P/'checks.csv',index=False);pd.DataFrame(ext).to_csv(P/'external_tides.csv',index=False)
print(summary.to_string(index=False));print(pd.DataFrame(checks).to_string(index=False));print(pd.DataFrame(ext).query("sample=='20-30' and t==0.3").to_string(index=False))
fig,axs=plt.subplots(3,1,figsize=(8,10),sharex=True,layout='constrained')
for p in params:
    x,d,avg,q,W,g=calc(5001,p);label=p[0]+' h^-1 Mpc'
    for ax,y in zip(axs,[d,W,abs(g)]):ax.plot(x,y,label=label);ax.axvline(1,color='gray',ls=':',lw=.6);ax.set_xlim(0,2.5);ax.grid(alpha=.2)
for ax,lab in zip(axs,['Density contrast','Normalized Weyl Q²','|d(Q²)/dx|']):ax.set_ylabel(lab)
axs[0].legend();axs[-1].set_xlabel('r / Rv');fig.suptitle('E10 | DES Y1 published best-fit profiles (derived, not direct curvature measurements)');fig.savefig(P/'profiles.png',dpi=160);plt.close(fig)
