import sys,zipfile,hashlib,io,json
from pathlib import Path
import pandas as pd,numpy as np
from scipy.integrate import cumulative_trapezoid
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
from scipy.linalg import solve
root=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(exist_ok=True)
with zipfile.ZipFile(root/'PVGU_Marco40_CPC04E.zip') as f:
 assert f.testzip() is None
 man=pd.read_csv(io.BytesIO(f.read('manifest.csv'))); checks=[]
 for row in man.itertuples():
  raw=f.read(row.file);ok=hashlib.sha256(raw).hexdigest()==row.sha256 and len(raw)==row.bytes;checks.append((row.file,ok));assert ok
 d=pd.read_csv(io.BytesIO(f.read('observables.csv')));prev=pd.read_csv(io.BytesIO(f.read('summary.csv'))).query("config=='nominal'")
with zipfile.ZipFile(root/'CF4_CPC04A.zip') as f:
 assert f.testzip() is None
 raw=f.read('CF4_All_Group_Velocities.csv');assert hashlib.sha256(raw).hexdigest()==json.loads(f.read('CF4_auditoria.json'))['sha256'];checks.append(('CF4 original CSV',True));meta=json.loads(f.read('CF4_metadata.json'));cat=pd.read_csv(io.BytesIO(raw));cat.columns=cat.columns.str.replace('kcf4allvel.','',regex=False);cat=cat.rename(columns={'pgc':'PGC'})
assert cat.PGC.is_unique and d.PGC.is_unique
pd.DataFrame(checks,columns=['file','verified']).to_csv(out/'input_audit.csv',index=False)
d=d.merge(cat[['PGC','glon','glat','RA','DE','DMzp','eDM','Vcmb']],on='PGC',suffixes=('','_raw'),validate='1:1');assert len(d)==8222 and np.allclose(d.mu_obs,d.DMzp) and np.allclose(d.eDM,d.eDM_raw) and np.allclose(d.z,d.Vcmb/299792.458)
d=d[d.KL>=.5].reset_index(drop=True);N=len(d);assert N==6764
c=299792.458;H=74.6;om=.30;z=d.z.to_numpy();zg=np.linspace(0,.25,25001);chi_s=CubicSpline(zg,c/H*cumulative_trapezoid(1/np.sqrt(om*(1+zg)**3+1-om),zg,initial=0));chi=chi_s(z);g=5/np.log(10)*(1+(1+z)*chi_s(z,1)/chi)/c
l,b=np.deg2rad(d.glon),np.deg2rad(d.glat);x,y,zz=np.cos(b)*np.cos(l),np.cos(b)*np.sin(l),np.sin(b);n=np.column_stack([x,y,zz]);q=np.column_stack([x*x-zz*zz,y*y-zz*zz,2*x*y,2*x*zz,2*y*zz]);xyz=d[['X','Y','Z']].to_numpy();neq=xyz/np.linalg.norm(xyz,axis=1)[:,None];r=(d.mu_obs-d.mu_ref).to_numpy();s=np.sqrt(d.eDM.to_numpy()**2+(250*g)**2);X=np.column_stack([np.ones(N),-g[:,None]*100*n,-g[:,None]*.01*H*chi[:,None]*q]);w=-g*d.v_R16.to_numpy()
def cube(L,shift=0):return np.unique(np.floor((xyz+shift)/L).astype(int),axis=0,return_inverse=True)[1]
angular=np.minimum((d.glon.to_numpy()%360//90).astype(int),3)+4*np.clip(np.floor((zz+1)*1.5).astype(int),0,2)
schemes={'angular':angular,'radial':np.digitize(z,[.025,.04,.06]),'cube40':cube(40),'cube60':cube(60)}
folds=[]
for name,block in schemes.items():
 for j in np.unique(block):
  te=np.where(block==j)[0];tr=np.where(block!=j)[0]
  if len(te)<30:continue
  if name.startswith('cube'):tr=tr[cKDTree(xyz[te]).query(xyz[tr],k=1)[0]>=16]
  if len(tr)<100 or np.linalg.matrix_rank(np.column_stack([X[tr],w[tr]])/s[tr,None])<10:continue
  folds.append((name,int(j),tr,te))
# Gram of A^T C^-1 A with independent blocks, Woodbury; diagonal case exact
from scipy.linalg import cholesky

def gram(A,ids,blocks,U):
 a=A/s[ids,None];G=a.T@a
 if U is None:return G
 u=U[ids]/s[ids,None];b=blocks[ids];nb=int(blocks.max())+1
 V=np.zeros((nb,4,4));T=np.zeros((nb,4,A.shape[1]));np.add.at(V,b,u[:,:,None]*u[:,None,:]);np.add.at(T,b,u[:,:,None]*a[:,None,:]);V+=np.eye(4)[None,:,:];Z=np.linalg.solve(V,T);return G-np.einsum('bik,bil->kl',T,Z)
# explicit dense control on 150 rows
rng=np.random.default_rng(412026);ii=rng.choice(N,150,replace=False);bb=cube(60);uu=np.column_stack([-g[:,None]*300*neq,np.full(N,.03)]);a=np.column_stack([X[ii],r[ii],r[ii]-w[ii]]);C=np.diag(s[ii]**2)+(uu[ii]@uu[ii].T)*(bb[ii,None]==bb[ii][None,:]);err=np.max(np.abs(gram(a,ii,bb,uu)-a.T@np.linalg.solve(C,a)));print('woodbury max abs',err);assert err<1e-8
rows=[];preds=[]
configs=[('diag',0,0,0),('L40_v150',40,150,0),('L40_v300',40,300,0),('L60_v150',60,150,0),('L60_v300',60,300,0),('L60_v300_shift',60,300,30)]
for label,L,sv,sh in configs:
 blocks=cube(L,sh) if L else None;U=np.column_stack([-g[:,None]*sv*neq,np.full(N,.03)]) if L else None
 for scheme,j,tr,te in folds:
  A=np.column_stack([X[tr],r[tr],r[tr]-w[tr]]);G=gram(A,tr,blocks,U);beta=solve(G[:9,:9],G[:9,9:],assume_a='pos');e=np.column_stack([r[te]-X[te]@beta[:,0],r[te]-w[te]-X[te]@beta[:,1]]);diag=np.sum((e/s[te,None])**2,axis=0);gls=np.diag(gram(e,te,blocks,U));rows.append((label,scheme,j,len(te),*diag,*gls))
  if label=='diag':preds.extend(zip([scheme]*len(te),[j]*len(te),d.PGC.iloc[te],d.eDM.iloc[te],*(e/s[te,None]).T))
 print('done',label,flush=True)
a=pd.DataFrame(rows,columns=['config','scheme','block','n','diag2','diag3','gls2','gls3']);a.to_csv(out/'folds.csv',index=False)
summ=[]
for (label,scheme),v in a.groupby(['config','scheme'],sort=False):
 a2,a3,b2,b3=v[['diag2','diag3','gls2','gls3']].sum();diff=(v.gls2-v.gls3);leave=100*(diff.sum()-diff)/(b2-v.gls2);equal=100*(np.mean(v.gls2/v.n)-np.mean(v.gls3/v.n))/np.mean(v.gls2/v.n);summ.append([label,scheme,v.n.sum(),len(v),a2/v.n.sum(),a3/v.n.sum(),100*(a2-a3)/a2,b2/v.n.sum(),b3/v.n.sum(),100*(b2-b3)/b2,int((diff>0).sum()),equal,leave.min(),leave.max()])
b=pd.DataFrame(summ,columns=['config','scheme','n','folds','diag2','diag3','gain_diag_pct','gls2','gls3','gain_gls_pct','favorable','gain_equal_block_pct','leave_one_min_pct','leave_one_max_pct']);b.to_csv(out/'summary.csv',index=False)
v=b.query("config=='diag'").merge(prev,on='scheme');err2=max(abs(v.diag2-v.m2).max(),abs(v.diag3-v.m3).max());assert err2<1e-8
p=pd.DataFrame(preds,columns=['scheme','block','PGC','eDM','resid2_std','resid3_std']);p['error_band']=pd.cut(p.eDM,[-np.inf,.25,.45,np.inf],labels=['<=.25','.25-.45','>.45']);p.to_csv(out/'oof_diagonal.csv',index=False);res=[]
for (sc,band),t in p.groupby(['scheme','error_band'],observed=True):
 m2=np.mean(t.resid2_std**2);m3=np.mean(t.resid3_std**2);res.append([sc,str(band),len(t),m2,m3,100*(m2-m3)/m2])
pd.DataFrame(res,columns=['scheme','error_band','n','m2','m3','gain_pct']).to_csv(out/'error_strata.csv',index=False)
(out/'audit.json').write_text(json.dumps(dict(woodbury_max_abs=float(err),reproduction_max_abs=float(err2),n=N,checks=len(checks),all_verified=True,metadata_columns=[x['name'] for x in meta['columns']],configurations=len(b)),indent=2));print(b.to_string(index=False));print(pd.read_csv(out/'error_strata.csv').to_string(index=False));print('reproduction',err2)
