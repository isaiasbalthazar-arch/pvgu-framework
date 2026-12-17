from pathlib import Path
import numpy as np, hashlib,csv
p=Path('/mnt/data/r015'); i=p/'input'
def save(n,rows):
 with (p/n).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
rows=[]; hashes=[]
for x in sorted(i.glob('*.out')):
 h=hashlib.sha256(x.read_bytes()).hexdigest();hashes.append(dict(name=x.name,bytes=x.stat().st_size,sha256=h))
for n in [1,2,3]:
 c=np.loadtxt(next(i.glob(f'*centers_central_constrained_{n}_ss*')),usecols=(0,1,2,4,7));s=np.loadtxt(next(i.glob(f'*sky_positions_central_constrained_{n}_ss*')))
 ids,ci,si=np.intersect1d(c[:,4].astype(int),s[:,4].astype(int),return_indices=True);xyz=c[ci,:3];ang=s[si,:2];
 for swap in [False,True]:
  ra,dec=ang[:,int(swap)],ang[:,1-int(swap)];valid=(abs(dec)<=90)&(ra>=0)&(ra<=360)
  r,d=np.deg2rad(ra[valid]),np.deg2rad(dec[valid]);u=np.stack([np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)],axis=1);x=xyz[valid];
  if not len(x):continue
  # test documented offset; fitted offset is exploratory diagnostic only
  fixed=np.array([700,375,50]);P=np.eye(3)-u[:,:,None]*u[:,None,:];fit=np.linalg.solve(P.sum(axis=0),np.einsum('nij,nj->i',P,x));
  def stats(off):
   y=x-off;cos=np.sum(u*y,axis=1)/np.linalg.norm(y,axis=1);a=np.rad2deg(np.arccos(np.clip(cos,-1,1)));return float(np.median(a)),float(np.quantile(a,.9))
  m,q=stats(fixed);mf,qf=stats(fit)
  rows.append(dict(catalog=n,matched_ids=len(ids),unique_centers=len(np.unique(c[:,4])),unique_sky=len(np.unique(s[:,4])),swap_RA_dec=swap,valid_sky=len(x),fixed_median_deg=m,fixed_p90_deg=q,fit_x=fit[0],fit_y=fit[1],fit_z=fit[2],fit_median_deg=mf,fit_p90_deg=qf))
save('void_coordinate_audit.csv',rows);save('void_catalog_hashes.csv',hashes)
# E_G use authors' own baseline, no new inference; marginal pulls only
save('e16_eg_benchmark.csv',[dict(z=z,measurement=m,sigma=s,authors_GR_prediction=t,marginal_pull=(m-t)/s,ratio=m/t,ratio_sigma=s/t,source='Blake et al 2016 doi:10.1093/mnras/stv2875') for z,m,s,t in [(.32,.48,.10,.41),(.57,.30,.07,.36)]])
# linearized logs: amplitude A, modified Poisson mu, eta slip: log dyn=log A+log mu; log lens=log A+log mu+log((1+eta)/2); log independently known matter amplitude=log A; at eta=1 derivative wrt eta=1/2. Structural illustration only.
J=np.array([[1.,1.,0.],[1.,1.,.5],[1.,0.,0.]])
rr=[]
for label,j in [('dynamics',J[:1]),('dynamics+lensing',J[:2]),('dynamics+lensing+matter',J)]:
 ss=np.linalg.svd(j,compute_uv=False);rr.append(dict(observables=label,n_parameters=3,rank=np.linalg.matrix_rank(j),singular_values=';'.join(map(str,ss))))
save('e16_rank.csv',rr)
print('void',rows);print('catalogs',len(hashes),len(set(a['sha256'] for a in hashes)));print('rank',rr)
