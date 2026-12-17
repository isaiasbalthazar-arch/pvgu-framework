from pathlib import Path
import hashlib,zipfile,io,json
import numpy as np,pandas as pd
from scipy.spatial import cKDTree
P=Path('/mnt/data'); O=P/'PVGU_Marco42B'
files=['borg_sdss_tweb.tar.gz','borg_sdss_tweb.ipynb.txt','borg_sdss_density.tar.gz','CF4_CPC04A.zip','PVGU_CPC04A_EDD.ipynb','jR_Elliptical gas.txt','jG_Elliptical gas.txt','TTT_main.ipynb']
a=[]
for f in files:
 b=(P/f).read_bytes(); a.append(dict(file=f,bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),md5=hashlib.md5(b).hexdigest()))
pd.DataFrame(a).to_csv(O/'input_audit.csv',index=False)
with zipfile.ZipFile(P/'CF4_CPC04A.zip') as z:
 raw=z.read('CF4_All_Group_Velocities.csv'); cf=pd.read_csv(io.BytesIO(raw)); print('CF4',cf.shape,hashlib.sha256(raw).hexdigest())
 print('CF4 fields',list(cf.columns))
d=pd.read_csv(P/'jG_Elliptical gas.txt',comment='#',sep=r'\s+'); scales=[]; blocks=[]
for line in (P/'jR_Elliptical gas.txt').read_text().splitlines():
 line=line.strip()
 if line.startswith('r='): scales.append(float(line[2:])); blocks.append([])
 elif line and not line.startswith(('#','j_R')): blocks[-1].append([float(v) for v in line.split()])
r=np.array(scales); R=np.array(blocks).transpose(1,0,2); G=d[['j_Gx','j_Gy','j_Gz']].to_numpy(); assert R.shape==(len(d),50,3); assert np.isfinite(R).all() and np.isfinite(G).all(); assert np.min(np.linalg.norm(R,axis=2))>0; assert np.min(np.linalg.norm(G,axis=1))>0
cos=np.einsum('ik,irk->ir',G,R)/(np.linalg.norm(G,axis=1)[:,None]*np.linalg.norm(R,axis=2)); assert np.max(abs(cos))<=1+1e-10
conflict=d.drop_duplicates().groupby('MaNGA_ID').size(); conflict=conflict[conflict>1].index
print('conflicting IDs',list(conflict)); print('scales',r[[0,-1]],'rows',len(d),'unique',d.MaNGA_ID.nunique(),'duplicates',d.duplicated().sum()); print('original peak',r[np.argmax(np.average(cos,axis=0,weights=np.sqrt(d.beta_TT)))],max(np.average(cos,axis=0,weights=np.sqrt(d.beta_TT))))
# compare duplicates in predictions, retaining index association
rep=[]
for id,g in d.groupby('MaNGA_ID'):
 if len(g)>1:
  ii=g.index.to_numpy(); rep.append(dict(id=id,rows=len(g),distinct_rows=len(g.drop_duplicates()),max_R_difference=np.max(np.abs(R[ii]-R[ii[0]]))))
pd.DataFrame(rep).to_csv(O/'duplicates.csv',index=False)
# fixed per-object 0.8 radius vs optimized scales; candidates factors clipped (only when outside support); same target support fixed model
rq=d.r_q.to_numpy(); x=d[['x_x','x_y','x_z']].to_numpy(); factors=np.arange(.5,1.11,.1); near=lambda arr: np.argmin(abs(r[None,:]-arr[:,None]),axis=1)
idx=near(.8*rq); fixed=cos[np.arange(len(d)),idx]; c26=cos[:,np.argmin(abs(r-2.6))]; fmat=np.column_stack([cos[np.arange(len(d)),near(k*rq)] for k in factors]);
# octants relative to box median for occupancy balance; block coordinates anchored at 0
out=[]; summary=[]; sizes=[]
for sample,base in [('first',~d.MaNGA_ID.duplicated()),('exclude_conflicts',~d.MaNGA_ID.duplicated()&~d.MaNGA_ID.isin(conflict))]:
 valid=np.asarray(base)&(.8*rq>=r[0])&(.8*rq<=r[-1]); ids=np.flatnonzero(valid); sizes.append(dict(sample=sample,n_unique=int(np.sum(base)),n_used=len(ids),n_outside=int(np.sum(base)-len(ids))))
 for scheme,grid in [('octant', (x>=np.median(x[ids],axis=0)).astype(int)),('L40',np.floor(x/40).astype(int)),('L80',np.floor(x/80).astype(int))]:
  _,labels=np.unique(grid,axis=0,return_inverse=True)
  for wt,w in [('sqrt_beta',np.sqrt(d.beta_TT.to_numpy())),('equal',np.ones(len(d)))]:
   rows=[]
   for label in np.unique(labels[ids]):
    te=ids[labels[ids]==label]; tr=ids[labels[ids]!=label]
    if len(te)<5: continue
    tr=tr[cKDTree(x[te]).query(x[tr])[0]>=20]
    if len(tr)<50: continue
    aidx=np.argmax(np.average(cos[tr],axis=0,weights=w[tr])); fidx=np.argmax(np.average(fmat[tr],axis=0,weights=w[tr])); scores=[np.average(a[te],weights=w[te]) for a in [fixed,c26,cos[:,aidx],fmat[:,fidx]]]
    row=dict(sample=sample,scheme=scheme,weight=wt,block=int(label),n_test=len(te),n_train=len(tr),weight_sum=w[te].sum(),scale_train=r[aidx],factor_train=factors[fidx],fixed08=scores[0],fixed26=scores[1],absolute_fit=scores[2],factor_fit=scores[3]); rows.append(row);out.append(row)
   f=pd.DataFrame(rows); s={k:np.average(f[k],weights=f.weight_sum) for k in ['fixed08','fixed26','absolute_fit','factor_fit']}; summary.append(dict(sample=sample,scheme=scheme,weight=wt,n_test=f.n_test.sum(),blocks=len(f),**s,delta_fixed08_abs=s['fixed08']-s['absolute_fit'],delta_factor_abs=s['factor_fit']-s['absolute_fit'],blocks_fixed08_better=int((f.fixed08>f.absolute_fit).sum()),blocks_factor_better=int((f.factor_fit>f.absolute_fit).sum())))
pd.DataFrame(out).to_csv(O/'folds.csv',index=False); pd.DataFrame(summary).to_csv(O/'summary.csv',index=False); pd.DataFrame(sizes).to_csv(O/'sample.csv',index=False)
print(pd.DataFrame(sizes).to_string(index=False));print(pd.DataFrame(summary).to_string(index=False)); print('nominal full sample per-scale peak (first IDs)',r[np.argmax(np.average(cos[~d.MaNGA_ID.duplicated()],axis=0,weights=np.sqrt(d.beta_TT[~d.MaNGA_ID.duplicated()])))])
