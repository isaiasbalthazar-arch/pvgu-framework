# E14: curvature scale benchmark on BORG reconstruction
# H0=67.4 km/s/Mpc, Om=.315, z=0 reference (not fit); static weak-field E part only.
import numpy as np
from scipy.special import xlogy
from scipy.constants import c, alpha, hbar, m_e, parsec
from transitions import out,spectral,border_mask,save
D=np.load(out/'borg_sdss_density.npz',allow_pickle=False)
T=np.load(out/'borg_sdss_tweb.npz',allow_pickle=False)
kl=np.zeros((128,)*3,np.float32)
for n,pr in zip(['voids','sheets','filaments','clusters'],[.14261,.59561,.24980,.01198]):
 p=T[n][::2,::2,::2].astype(np.float32);kl+=xlogy(p,p/pr)/np.log(2)
H=67400/(1e6*parsec);Om=.315;ol=1-Om;L=3*(H/c)**2*ol
e=hbar/(m_e*c);a=alpha/np.pi*e*e
rows=[]
for R,d,q in spectral(D['mean'],750/256,[16],2):
 mask=border_mask(d.shape,int(np.ceil(3*R/(750/128))))&(kl>=.5)
 for name,sel in [('all_selected',mask),('underdense',mask&(d<0)),('overdense',mask&(d>=0)),('delta_0.4_0.6',mask&(d>=.4)&(d<.6))]:
  x=d[sel].astype(np.float64);y=q[sel].astype(np.float64)
  rkk=3*(H/c)**2*Om*(1+x)
  w=12*(H/c)**4*Om**2*y
  qeds=a*np.sqrt(w)
  rows.append(dict(R=R,selection=name,n=len(x),delta_median=np.median(x),Rkk_median=np.median(rkk),sqrtW_median=np.median(np.sqrt(w)),sqrtW_p90=np.quantile(np.sqrt(w),.9),Rscalar_median=np.median(rkk+4*L),QED_Weyl_scale_median=np.median(qeds),QED_Weyl_scale_p90=np.quantile(qeds,.9),QED_Weyl_scale_max=qeds.max()))
save('e14_curvature_scale.csv',rows)
print(rows)
