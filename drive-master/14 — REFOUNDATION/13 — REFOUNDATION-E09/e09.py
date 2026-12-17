from pathlib import Path
import numpy as np,pandas as pd
from scipy.spatial.distance import pdist
from scipy.integrate import quad
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
NMC=100000
# E08 definitions: group integer source and average clumps per letter, equal source weight.
def axes(d):
 d=d.copy();d['system']=d.id.str.extract(r'^(\d+)').astype(int);d['letter']=d.id.str[-1]
 ra,dec=d.ra_deg.mean(),d.dec_deg.mean();d['x']=(d.ra_deg-ra)*np.cos(np.deg2rad(dec))*3600;d['y']=(d.dec_deg-dec)*3600
 rows=[]
 for sid,g in d.groupby('system'):
  a=g.groupby('letter')[['x','y']].mean().to_numpy()
  if len(a)<2:continue
  c=a.mean(0);t=a-c;w,v=np.linalg.eigh(t.T@t/len(a));u=v[:,-1];pa=np.arctan2(u[0],u[1])%np.pi
  rows.append([sid,*c,pa,np.degrees(pa),pdist(a).max(),len(a)])
 return pd.DataFrame(rows,columns=['system','east_arcsec','north_arcsec','pa_rad','pa_deg','extent_arcsec','n_letters'])
def test(a,cluster,label,seed,strat=False):
 n=len(a);i,j=np.triu_indices(n,1);pos=a[['east_arcsec','north_arcsec']].to_numpy();dist=pdist(pos);ang=a.pa_rad.to_numpy();c=np.cos(2*(ang[i]-ang[j]));R=abs(np.exp(2j*ang).mean());base=(n*R**2-1)/(n-1);assert abs(c.mean()-base)<1e-12
 med=np.median(dist);near=dist<=med;far=~near;bins=np.digitize(dist,[15,30,60]);dm=dist-dist.mean();dd=np.linalg.norm(dm);obs=np.corrcoef(dist,c)[0,1];dif=c[near].mean()-c[far].mean()
 rng=np.random.default_rng(seed);null=[];nd=[];bvals=[[] for _ in range(4)]
 # batch memory; statistic and bins unchanged from E08
 for batch in range(0,NMC,1000):
  m=min(1000,NMC-batch);perm=np.tile(np.arange(n),(m,1))
  groups=[np.arange(n)] if not strat else [np.flatnonzero(a.extent_arcsec.to_numpy()<10),np.flatnonzero(a.extent_arcsec.to_numpy()>=10)]
  for ix in groups:
   if len(ix)>1:perm[:,ix]=ix[np.argsort(rng.random((m,len(ix))),axis=1)]
  ap=ang[perm];cp=np.cos(2*(ap[:,i]-ap[:,j]));null.extend((cp@dm)/(np.linalg.norm(cp-cp.mean(axis=1,keepdims=True),axis=1)*dd));nd.extend(cp[:,near].mean(1)-cp[:,far].mean(1))
  for b in range(4):
   if (bins==b).any():bvals[b].extend(cp[:,bins==b].mean(1))
 null=np.array(null);nd=np.array(nd);p=lambda v,o:(1+np.count_nonzero(abs(v-v.mean())>=abs(o-v.mean())))/(NMC+1)
 br=[]
 for b in range(4):
  ix=bins==b
  if ix.any():br.append([cluster,label,b,ix.sum(),dist[ix].mean(),c[ix].mean(),*np.quantile(bvals[b],[.025,.975])])
 loo=[np.corrcoef(dist[(i!=k)&(j!=k)],c[(i!=k)&(j!=k)])[0,1] for k in range(n)]
 return [cluster,label,n,len(c),R,np.degrees(np.angle(np.exp(2j*ang).mean())/2)%180,base,obs,p(null,obs),null.mean(),dif,p(nd,dif),min(loo),max(loo)],br
# Exploratory GTZA: predeclared split along centroid PCA major axis, median cut, no scan.
# Compare axial mean resultant between halves and cross-boundary vs within-half C2.
def transition(a,cluster,seed):
 xy=a[['east_arcsec','north_arcsec']].to_numpy();xy-=xy.mean(0);_,v=np.linalg.eigh(xy.T@xy);u=v[:,-1];u*=np.sign(u[0]) or 1;t=xy@u;side=t<=np.median(t);ang=a.pa_rad.to_numpy();z=np.exp(2j*ang);i,j=np.triu_indices(len(z),1);cross=side[i]!=side[j];c=np.cos(2*(ang[i]-ang[j]));obs=c[~cross].mean()-c[cross].mean();rng=np.random.default_rng(seed);null=[]
 for k in range(100):
  p=np.argsort(rng.random((1000,len(z))),axis=1);cp=np.cos(2*(ang[p[:,i]]-ang[p[:,j]]));null.extend(cp[:,~cross].mean(1)-cp[:,cross].mean(1))
 null=np.array(null);p=(1+np.count_nonzero(abs(null-null.mean())>=abs(obs-null.mean())))/(len(null)+1)
 m1=z[side].mean();m2=z[~side].mean();delta=abs(np.degrees(np.angle(m1*m2.conjugate())/2));return [cluster,side.sum(),(~side).sum(),abs(m1),abs(m2),delta,c[~cross].mean(),c[cross].mean(),obs,p]
S=[];B=[];T=[]
for k,(name,fn) in enumerate([('A2744','a2744_table3.csv'),('M0416','m0416_table_a1.csv')]):
 d=pd.read_csv(P/fn);assert d.id.is_unique;print(name,'images',len(d),'sources',d.id.str.extract(r'^(\d+)')[0].nunique());a=axes(d);a.to_csv(P/(name+'_axes.csv'),index=False)
 for l,(label,aa,strat) in enumerate([('all',a,False),('extent_stratified',a,True),('wide_ge_10',a.query('extent_arcsec>=10'),False)]):
  s,b=test(aa,name,label,20261209+k*100+l,strat);S.append(s);B+=b
 T.append(transition(a,name,20261209+k))
s=pd.DataFrame(S,columns=['cluster','selection','n','pairs','R2','PA_deg','C_all','pearson_r','p_perm','null_mean_r','near_minus_far','p_diff','loo_min','loo_max']);s.to_csv(P/'summary.csv',index=False);print(s.to_string(index=False))
b=pd.DataFrame(B,columns=['cluster','selection','bin','n_pairs','mean_distance_arcsec','C2','null_lo','null_hi']);b.to_csv(P/'distance_bins.csv',index=False);print(b.query('selection=="all"').to_string(index=False))
t=pd.DataFrame(T,columns=['cluster','n_left','n_right','R_left','R_right','axial_delta_deg','C_within','C_cross','difference','p_perm']);t.to_csv(P/'transition_exploratory.csv',index=False);print(t.to_string(index=False))
# Analytic Plummer projected lens control, not fit to cluster. psi=b^2/2 log(r^2+s^2).
# kappa=b^2*s^2/(r^2+s^2)^2; |gamma|=b^2*r^2/(r^2+s^2)^2; b=s=1.
r=np.linspace(0,4,4001);kap=1/(1+r*r)**2;gam=r*r/(1+r*r)**2;grad=4*r/(1+r*r)**3
pd.DataFrame({'r_over_s':r,'kappa':kap,'shear':gam,'abs_grad_kappa':grad}).to_csv(P/'plummer_control.csv',index=False)
print('Plummer maxima |grad kappa|, shear:',r[grad.argmax()],r[gam.argmax()],'analytic',1/np.sqrt(5),1.)
fig,ax=plt.subplots(figsize=(7,4.5))
for name in ['A2744','M0416']:
 x=b[(b.cluster==name)&(b.selection=='all')];ax.plot(x.mean_distance_arcsec,x.C2,'o-',label=name);ax.axhline(s[(s.cluster==name)&(s.selection=='all')].C_all.iloc[0],ls='--',alpha=.5)
ax.set(xlabel='Centroid separation (arcsec)',ylabel='Axial correlation C2',ylim=(-1,1.05));ax.grid(alpha=.2);ax.legend();fig.tight_layout();fig.savefig(P/'comparison.png',dpi=180);plt.close(fig)
