import numpy as np, pandas as pd
from scipy.stats import rankdata
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
N=65; dx=4.; L=N*dx
k=2*np.pi*np.fft.fftfreq(N,dx); K=np.meshgrid(k,k,k,indexing='ij',sparse=True); k2=sum(v*v for v in K); kr=np.sqrt(k2); inv=np.divide(1,k2,out=np.zeros_like(k2),where=k2>0)
classes=['void','sheet','filament','knot']; rows=[]; checks=[]; compares=[]; interfaces=[]
def run(d):
    dk=np.fft.fftn(d); T=np.empty(d.shape+(3,3));
    for i in range(3):
        for j in range(i,3): T[...,i,j]=T[...,j,i]=np.fft.ifftn(dk*K[i]*K[j]*inv).real
    e=np.linalg.eigvalsh(T); s=e-e.mean(axis=-1,keepdims=True); q=1.5*np.sum(s*s,axis=-1)
    grad=np.sqrt(sum(np.fft.ifftn(1j*Ki*np.fft.fftn(q)).real**2 for Ki in K))
    return e,q,grad, np.max(np.abs(e.sum(-1)-d))
for seed in [20261207,20261208,20261209]:
    rng=np.random.default_rng(seed); noise=rng.normal(size=(N,)*3)
    spec=kr/(1+(kr/.15)**2)**2*np.exp(-(kr/.65)**2)
    g=np.fft.ifftn(np.fft.fftn(noise)*np.sqrt(spec)).real; g-=g.mean();g*=1.1/g.std()
    rho=np.exp(g); rho/=rho.mean();
    for kind, base in [('gaussian',g),('lognormal',rho-1)]:
        for R in [4.,8.]:
            d=np.fft.ifftn(np.fft.fftn(base)*np.exp(-k2*R*R/2)).real;d-=d.mean()
            e,q,grad,terr=run(d)
            checks.append(dict(seed=seed,field=kind,R=R,trace_error=terr,mean_q=q.mean(),var_delta=d.var(),identity_error=abs(q.mean()-d.var()),min_delta=d.min()))
            for th in [0.,.2,.4]:
                lab=(e>th).sum(-1); lo,hi=np.quantile(q,[.1,.9]);
                for c,name in enumerate(classes):
                    mask=lab==c; v=q[mask]; dd=d[mask];
                    rows.append(dict(seed=seed,field=kind,R=R,threshold=th,env=name,n=mask.sum(),volume=mask.mean(),mean_delta=dd.mean() if len(dd) else np.nan,q10=np.quantile(v,.1) if len(v) else np.nan,median_q=np.median(v) if len(v) else np.nan,q90=np.quantile(v,.9) if len(v) else np.nan,low_decile=np.mean(v<=lo) if len(v) else np.nan,high_decile=np.mean(v>=hi) if len(v) else np.nan))
                for c in range(3):
                    a=q[lab==c]; b=q[lab==c+1]; n,m=len(a),len(b)
                    auc=(rankdata(np.r_[a,b])[n:].sum()-m*(m+1)/2)/(n*m) if n*m else np.nan
                    compares.append(dict(seed=seed,field=kind,R=R,threshold=th,comparison=classes[c+1]+' > '+classes[c],auc=auc))
                boundary=np.zeros(lab.shape,bool)
                for axis in range(3):
                    for shift in [-1,1]:boundary|=lab!=np.roll(lab,shift,axis)
                interfaces.append(dict(seed=seed,field=kind,R=R,threshold=th,boundary_fraction=boundary.mean(),median_grad_boundary=np.median(grad[boundary]),median_grad_interior=np.median(grad[~boundary]) if (~boundary).any() else np.nan))
                if seed==20261207 and kind=='lognormal' and R==4 and th==0:
                    fig,ax=plt.subplots(1,3,figsize=(13,4));
                    for a,z,title,cmap in zip(ax,[d[:,:,N//2],q[:,:,N//2],lab[:,:,N//2]],['Density contrast','Tidal intensity Q','T-web class'],['RdBu_r','viridis','viridis']):
                        im=a.imshow(z.T,origin='lower',extent=[0,L,0,L],cmap=cmap);a.set_title(title);a.set_xlabel('Mpc/h');fig.colorbar(im,ax=a,shrink=.7)
                    ax[0].set_ylabel('Mpc/h');fig.suptitle('Synthetic lognormal field — not observations');fig.tight_layout();fig.savefig(P/'slice.png',dpi=140);plt.close(fig)
for name,data in [('environments',rows),('checks',checks),('pairwise',compares),('interfaces',interfaces)]:pd.DataFrame(data).to_csv(P/(name+'.csv'),index=False)
# observational summary from published Table 2; no tidal distribution is available in table
pd.DataFrame({'env':classes,'mean_delta':[-.85,-.56,1.03,8.30],'mean_rho_over_reference':[.15,.44,2.03,9.30]}).to_csv(P/'observational_table2.csv',index=False)
for kind in ['gaussian','lognormal']:
 for R in [4.,8.]:
  a=pd.DataFrame(rows).query('field==@kind and R==@R and threshold==0');print(kind,R);print(a.groupby('env',sort=False)[['volume','mean_delta','q10','median_q','q90','low_decile','high_decile']].mean().round(5).to_string())
print('lognormal threshold sensitivity (mean of per-seed medians)');print(pd.DataFrame(rows).query('field=="lognormal"').groupby(['R','threshold','env']).median_q.mean().unstack().round(5).to_string())
print('pairwise');print(pd.DataFrame(compares).query('field=="lognormal" and R==4 and threshold==0').groupby('comparison').auc.mean())
print('interfaces');print(pd.DataFrame(interfaces).query('field=="lognormal" and R==4 and threshold==0').to_string(index=False));print('max errors',pd.DataFrame(checks)[['trace_error','identity_error']].max().to_dict())
