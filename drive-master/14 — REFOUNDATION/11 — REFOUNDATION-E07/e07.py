from pathlib import Path
import numpy as np
import pandas as pd
P=Path(__file__).resolve().parent
# Published observations: Bergamini et al., arXiv:2207.09416v1 Table 3, manually transcribed.
d=pd.read_csv(P/'a2744_table3.csv'); assert len(d)==90 and d.id.is_unique
# Prefix before decimal is a parent system, not an independent clump.
d['system']=d.id.str.split('.').str[0].astype(int)
d['family']=d.id.str[:-1]
d['image_letter']=d.id.str[-1]
ra0,dec0=d.ra_deg.mean(),d.dec_deg.mean()
d['east_arcsec']=(d.ra_deg-ra0)*np.cos(np.deg2rad(dec0))*3600
d['north_arcsec']=(d.dec_deg-dec0)*3600
# Descriptive orientation of each system's image positions; consolidate clumps per letter.
def axes(df):
 rows=[]
 for sid,grp in df.groupby('system'):
  a=grp.groupby('image_letter')[['east_arcsec','north_arcsec']].mean().to_numpy()
  if len(a)<2:continue
  t=a-a.mean(axis=0); cov=t.T@t/len(a); val,vec=np.linalg.eigh(cov); v=vec[:,-1]
  angle=np.degrees(np.arctan2(v[0],v[1]))%180 # east of north
  rows.append([sid,len(grp),len(a),angle,(val[1]-val[0])/val.sum(),val[0],val[1]])
 return pd.DataFrame(rows,columns=['system','n_rows','n_image_letters','pa_deg_east_of_north','anisotropy','eig_minor_arcsec2','eig_major_arcsec2'])
rng=np.random.default_rng(20261207)
res=[]
for label,df in [('all',d),('qf_ge_2',d[d.qf>=2]),('qp_le_2',d[d.qp<=2]),('qf_ge_2_qp_le_2',d[(d.qf>=2)&(d.qp<=2)])]:
 a=axes(df); a.to_csv(P/f'axes_{label}.csv',index=False)
 z=np.exp(2j*np.deg2rad(a.pa_deg_east_of_north.to_numpy())); R=abs(z.mean()); pa=np.degrees(np.angle(z.mean())/2)%180
 n=len(z); Rnull=np.abs(np.exp(2j*rng.uniform(0,np.pi,(100000,n))).mean(axis=1));p=(1+(Rnull>=R).sum())/(len(Rnull)+1)
 # leave-one-parent-out sensitivity
 loo=np.array([abs(np.delete(z,i).mean()) for i in range(n)])
 res.append([label,len(df),n,R,pa,p,loo.min(),loo.max()])
 print(label,'rows',len(df),'systems',n,'R',R,'PA',pa,'p_iso',p,'loo',loo.min(),loo.max())
pd.DataFrame(res,columns=['selection','n_rows','n_systems','R2','mean_pa_deg','p_uniform_axial','loo_min_R2','loo_max_R2']).to_csv(P/'orientation_controls.csv',index=False)
print('families',d.family.nunique(),'parent systems',d.system.nunique(),'z range',d.z_spec.min(),d.z_spec.max())
# Analytic periodic manufactured potential, independent test of Fourier shear reconstruction.
N=128; x=np.arange(N)*2*np.pi/N; X,Y=np.meshgrid(x,x,indexing='xy')
# sum a cos(m*x+n*y+phase)
terms=[(.12,2,1,.3),(.08,1,-3,.7),(.03,4,2,-.9)]
hxx=hyy=hxy=0
for amp,m,n,phase in terms:
 c=amp*np.cos(m*X+n*Y+phase);hxx=hxx-m*m*c;hyy=hyy-n*n*c;hxy=hxy-m*n*c
kap=(hxx+hyy)/2; g1=(hxx-hyy)/2;g2=hxy
kx,ky=np.meshgrid(np.fft.fftfreq(N)*N,np.fft.fftfreq(N)*N,indexing='xy');k2=kx*kx+ky*ky
D1=np.divide(kx*kx-ky*ky,k2,out=np.zeros_like(k2),where=k2>0);D2=np.divide(2*kx*ky,k2,out=np.zeros_like(k2),where=k2>0)
K=np.fft.fft2(kap);r1=np.fft.ifft2(D1*K).real;r2=np.fft.ifft2(D2*K).real
G1,G2=np.fft.fft2(r1),np.fft.fft2(r2);ke=np.fft.ifft2(D1*G1+D2*G2).real;kb=np.fft.ifft2(-D2*G1+D1*G2).real
# mass sheet: reduced shear invariant under lambda scaling and constant sheet; synthetic test avoids critical denominator
l=.8; kk=.15+.1*kap; gg=.1*(g1+1j*g2); g=gg/(1-kk); gs=l*gg/(1-(l*kk+1-l))
checks={'gamma1_max_error':np.max(abs(r1-g1)),'gamma2_max_error':np.max(abs(r2-g2)),'kappa_E_max_error':np.max(abs(ke-kap)),'kappa_B_max':np.max(abs(kb)),'reduced_shear_mass_sheet_max_error':np.max(abs(g-gs))}
print(checks); pd.DataFrame([checks]).to_csv(P/'synthetic_checks.csv',index=False)
d.to_csv(P/'catalog_tangent_plane.csv',index=False)
# Additional exploratory sensitivity: retain only widely separated images (>10 arcsec).
# This threshold was chosen after the initial run, so the result is descriptive.
from scipy.spatial.distance import pdist
wide=[]
for sid,grp in d.groupby('system'):
 a=grp.groupby('image_letter')[['east_arcsec','north_arcsec']].mean().to_numpy()
 if len(a)>=2 and pdist(a).max()>=10:wide.append(sid)
a=axes(d[d.system.isin(wide)]); z=np.exp(2j*np.deg2rad(a.pa_deg_east_of_north));print('wide >=10 arcsec',len(a),abs(z.mean()),np.degrees(np.angle(z.mean())/2)%180)
# Produce real-data diagnostic figure: dots are the 90 table entries, axes are PCA of image-letter centroids.
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(8,7));ax.scatter(d.east_arcsec,d.north_arcsec,s=18,alpha=.6,label='90 posições observadas')
for sid,grp in d.groupby('system'):
 a=grp.groupby('image_letter')[['east_arcsec','north_arcsec']].mean().to_numpy();t=a-a.mean(0);vals,vecs=np.linalg.eigh(t.T@t/len(a));v=vecs[:,-1]*np.sqrt(max(vals[-1],0));c=a.mean(0)
 ax.plot([c[0]-v[0],c[0]+v[0]],[c[1]-v[1],c[1]+v[1]],alpha=.65,lw=1.4)
 ax.annotate(str(sid),c,fontsize=8)
ax.set(xlabel='Leste (arcsec)',ylabel='Norte (arcsec)',title='Abell 2744 — posições de imagens múltiplas e eixos por sistema',aspect='equal');ax.grid(alpha=.2);ax.legend(loc='best');fig.tight_layout();fig.savefig(P/'a2744_axes.png',dpi=180);plt.close(fig)
