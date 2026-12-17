from pathlib import Path
import numpy as np,pandas as pd
from scipy.spatial.distance import pdist
from scipy.integrate import quad
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
NMC=100000; seed=20261208
# Protocol: bins 0, 15, 30, 60, infinity arcsec; primary continuous pair correlation
# between centroid distance and cos(2 delta PA); two-sided permutation conditional
# on empirical axial distribution. Secondary median split. Sensitivity: E07 quality
# filters and extent >=10 arcsec already explored in E07; stratify permutations by extent.
d=pd.read_csv(P/'a2744_table3.csv'); assert len(d)==90 and d.id.is_unique
ra0,dec0=d.ra_deg.mean(),d.dec_deg.mean()
d['x']=(d.ra_deg-ra0)*np.cos(np.deg2rad(dec0))*3600;d['y']=(d.dec_deg-dec0)*3600
d['system']=d.id.str.split('.').str[0].astype(int);d['letter']=d.id.str[-1]
def axes(df):
 rows=[]
 for sid,grp in df.groupby('system'):
  a=grp.groupby('letter')[['x','y']].mean().to_numpy()
  if len(a)<2:continue
  c=a.mean(0);t=a-c;w,v=np.linalg.eigh(t.T@t/len(a));u=v[:,-1];pa=np.arctan2(u[0],u[1])%np.pi
  rows.append([sid,*c,pa,np.degrees(pa),pdist(a).max(),len(a)])
 return pd.DataFrame(rows,columns=['system','east_arcsec','north_arcsec','pa_rad','pa_deg','extent_arcsec','n_letters'])
def run(a,label,seed,strat=False,save=False):
 n=len(a);i,j=np.triu_indices(n,1);pos=a[['east_arcsec','north_arcsec']].to_numpy();dist=pdist(pos);ang=a.pa_rad.to_numpy();c=np.cos(2*(ang[i]-ang[j]));R=abs(np.exp(2j*ang).mean());base=(n*R*R-1)/(n-1);assert abs(c.mean()-base)<1e-12
 med=np.median(dist);near=dist<=med;far=~near;bins=np.digitize(dist,[15,30,60]);dm=dist-dist.mean();dd=np.linalg.norm(dm)
 stat=lambda v: (v@dm)/(np.linalg.norm(v-v.mean(axis=-1,keepdims=True),axis=-1)*dd)
 obs=float(stat(c));dif=float(c[near].mean()-c[far].mean());rng=np.random.default_rng(seed)
 # permute angles assigned to fixed system centroids. Optional conditioning on wide/compact extent.
 perm=np.tile(np.arange(n),(NMC,1))
 if strat:
  for ix in [np.flatnonzero(a.extent_arcsec.to_numpy()<10),np.flatnonzero(a.extent_arcsec.to_numpy()>=10)]:
   if len(ix)>1:perm[:,ix]=ix[np.argsort(rng.random((NMC,len(ix))),axis=1)]
 else:perm=np.argsort(rng.random((NMC,n)),axis=1)
 ap=ang[perm];cp=np.cos(2*(ap[:,i]-ap[:,j]));null=stat(cp);nd=cp[:,near].mean(1)-cp[:,far].mean(1);p=(1+np.count_nonzero(np.abs(null-null.mean())>=abs(obs-null.mean())))/(NMC+1);pdif=(1+np.count_nonzero(np.abs(nd-nd.mean())>=abs(dif-nd.mean())))/(NMC+1)
 br=[]
 for b in range(4):
  ix=bins==b
  if ix.any():
   cb=cp[:,ix].mean(1);br.append([label,b,int(ix.sum()),dist[ix].mean(),c[ix].mean(),cb.mean(),*np.quantile(cb,[.025,.975])])
 if save:
  a.to_csv(P/'centroids_axes.csv',index=False);pd.DataFrame({'system_i':a.system.to_numpy()[i],'system_j':a.system.to_numpy()[j],'distance_arcsec':dist,'Cij':c}).to_csv(P/'pairs.csv',index=False)
  loo=[]
  for k in range(n):
   keep=(i!=k)&(j!=k);loo.append(np.corrcoef(dist[keep],c[keep])[0,1])
  print('primary LOO slope correlation range',min(loo),max(loo),'distance range',dist.min(),dist.max(),'global',base)
  pd.DataFrame({'excluded_system':a.system,'pearson_distance_Cij':loo}).to_csv(P/'leave_one_out.csv',index=False)
 return [label,n,len(c),R,base,med,c[near].mean(),c[far].mean(),dif,nd.mean(),pdif,obs,null.mean(),p,*np.quantile(null,[.025,.975])],br
summ=[];bins=[]
for k,(label,df) in enumerate([('all',d),('qf_ge_2',d[d.qf>=2]),('qp_le_2',d[d.qp<=2]),('both',d[(d.qf>=2)&(d.qp<=2)])]):
 a=axes(df);s,b=run(a,label,seed+k,save=(label=='all'));summ.append(s);bins+=b
for k,(label,a,strat) in enumerate([('all_extent_stratified',axes(d),True),('wide_ge_10',axes(d).query('extent_arcsec>=10'),False)]):
 s,b=run(a,label,seed+10+k,strat=strat);summ.append(s);bins+=b
cols=['selection','n_systems','n_pairs','R2','C_all','median_distance_arcsec','C_near','C_far','near_minus_far','null_mean_diff','p_diff_two_sided','pearson_r','null_mean_r','p_r_two_sided','null_r_q025','null_r_q975']
s=pd.DataFrame(summ,columns=cols);s.to_csv(P/'summary.csv',index=False);print(s.to_string(index=False))
b=pd.DataFrame(bins,columns=['selection','bin','n_pairs','mean_distance_arcsec','C2','null_mean','null_q025','null_q975']);b.to_csv(P/'distance_bins.csv',index=False);print(b.to_string(index=False))
# Physical conversion illustration: flat LCDM, H0=70, Om=.3 (not inferred here), lens z=.3072.
z=.3072;DA=299792.458/70*quad(lambda z:1/np.sqrt(.3*(1+z)**3+.7),0,z)[0]/(1+z);print('DA Mpc',DA,'kpc/arcsec',DA*1000*np.pi/648000)
# Plot conditional baseline, not independent error bars or confidence intervals.
x=b[b.selection=='all'];fig,ax=plt.subplots(figsize=(7,4.5));ax.axhline(s.C_all.iloc[0],ls='--',label='Global alignment baseline');ax.errorbar(x.mean_distance_arcsec,x.null_mean,yerr=[x.null_mean-x.null_q025,x.null_q975-x.null_mean],fmt='o',capsize=4,label='95% permutation interval');ax.plot(x.mean_distance_arcsec,x.C2,'o-',label='Observed position axes');ax.set(xlabel='Centroid separation (arcsec)',ylabel='Axial correlation C2',ylim=(-1,1.05));ax.legend();ax.grid(alpha=.2);fig.tight_layout();fig.savefig(P/'correlation.png',dpi=180);plt.close(fig)
