import numpy as np,pandas as pd,zipfile,hashlib,io,json,sys
from pathlib import Path
from scipy.spatial import cKDTree
from scipy.integrate import cumulative_trapezoid
from scipy.interpolate import CubicSpline
root=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(exist_ok=True)
checks=[]
for name in ['PVGU_Marco40_CPC04E.zip','PVGU_Marco41_CPC04F.zip']:
 with zipfile.ZipFile(root/name) as f:
  assert f.testzip() is None
  for row in pd.read_csv(io.BytesIO(f.read('manifest.csv'))).itertuples():
   raw=f.read(row.file);assert hashlib.sha256(raw).hexdigest()==row.sha256 and len(raw)==row.bytes;checks.append([name,row.file,True])
  if '40_' in name:d=pd.read_csv(io.BytesIO(f.read('observables.csv')));ref=pd.read_csv(io.BytesIO(f.read('summary.csv'))).query("config=='nominal'")
  else:oof=pd.read_csv(io.BytesIO(f.read('oof_diagonal.csv')))
with zipfile.ZipFile(root/'CF4_CPC04A.zip') as f:
 assert f.testzip() is None;raw=f.read('CF4_All_Group_Velocities.csv');assert hashlib.sha256(raw).hexdigest()==json.loads(f.read('CF4_auditoria.json'))['sha256'];checks.append(['CF4_CPC04A.zip','CF4_All_Group_Velocities.csv',True]);cat=pd.read_csv(io.BytesIO(raw));cat.columns=cat.columns.str.replace('kcf4allvel.','',regex=False);cat=cat.rename(columns={'pgc':'PGC'})
d=d.merge(cat[['PGC','glon','glat','DMzp','eDM','Vcmb']],on='PGC',suffixes=('','_raw'),validate='1:1');assert len(d)==8222 and np.allclose(d.mu_obs,d.DMzp) and np.allclose(d.eDM,d.eDM_raw) and np.allclose(d.z,d.Vcmb/299792.458)
d=d[d.KL>=.5].reset_index(drop=True);N=len(d);assert N==6764
pd.DataFrame(checks,columns=['zip','file','verified']).to_csv(out/'input_audit.csv',index=False)
c=299792.458;H=74.6;om=.30;z=d.z.to_numpy();zg=np.linspace(0,.25,25001);ch=CubicSpline(zg,c/H*cumulative_trapezoid(1/np.sqrt(om*(1+zg)**3+1-om),zg,initial=0));chi=ch(z);g=5/np.log(10)*(1+(1+z)*ch(z,1)/chi)/c
l,b=np.deg2rad(d.glon),np.deg2rad(d.glat);x,y,zz=np.cos(b)*np.cos(l),np.cos(b)*np.sin(l),np.sin(b);n=np.column_stack([x,y,zz]);q=np.column_stack([x*x-zz*zz,y*y-zz*zz,2*x*y,2*x*zz,2*y*zz]);xyz=d[['X','Y','Z']].to_numpy();r=(d.mu_obs-d.mu_ref).to_numpy();s=np.sqrt(d.eDM.to_numpy()**2+(250*g)**2);X=np.column_stack([np.ones(N),-g[:,None]*100*n,-g[:,None]*.01*H*chi[:,None]*q]);w=-g*d.v_R16.to_numpy()
def cube(L):return np.unique(np.floor(xyz/L).astype(int),axis=0,return_inverse=True)[1]
ang=np.minimum((d.glon.to_numpy()%360//90).astype(int),3)+4*np.clip(np.floor((zz+1)*1.5).astype(int),0,2);rad=np.digitize(z,[.025,.04,.06]);schemes={'angular':ang,'radial':rad,'cube40':cube(40),'cube60':cube(60)}
# global cell counts for a given fold side; never use targets
weights={'diag':None,'balanced40':cube(40),'balanced60':cube(60),'balanced_ang_rad':ang*4+rad}
def wt(ids,groups):
 if groups is None:return np.ones(len(ids))
 _,inv,ct=np.unique(groups[ids],return_inverse=True,return_counts=True);return np.clip(len(ids)/len(ct)/ct[inv],.25,4)
rows=[]
for scheme,block in schemes.items():
 for j in np.unique(block):
  te=np.where(block==j)[0];tr=np.where(block!=j)[0]
  if len(te)<30:continue
  if scheme.startswith('cube'):tr=tr[cKDTree(xyz[te]).query(xyz[tr],k=1)[0]>=16]
  if len(tr)<100 or np.linalg.matrix_rank(np.column_stack([X[tr],w[tr]])/s[tr,None])<10:continue
  for label,groups in weights.items():
   # use training occupancy from training side. Test weighting occupancy from full held-out fold;
   # aggregate with mean-normalized weights per fold so sizes remain comparable.
   a,b=wt(tr,groups),wt(te,groups);a=a/a.mean();b=b/b.mean();scale=np.sqrt(a)/s[tr];A=X[tr]*scale[:,None];beta=np.linalg.lstsq(A,np.column_stack([r[tr],r[tr]-w[tr]])*scale[:,None],rcond=None)[0];e=np.column_stack([r[te]-X[te]@beta[:,0],r[te]-w[te]-X[te]@beta[:,1]])/s[te,None];score=(b[:,None]*e**2).sum(0);unweighted=(e**2).sum(0);rows.append([label,scheme,j,len(te),len(tr),b.sum()**2/(b@b),*score,*unweighted])
a=pd.DataFrame(rows,columns=['weight','scheme','block','n','ntrain','kish_test','m2_sum','m3_sum','m2_unweighted_sum','m3_unweighted_sum']);a.to_csv(out/'folds.csv',index=False)
rows=[]
for (label,scheme),t in a.groupby(['weight','scheme'],sort=False):
 n=t.n.sum();m2=t.m2_sum.sum()/n;m3=t.m3_sum.sum()/n;u2=t.m2_unweighted_sum.sum()/n;u3=t.m3_unweighted_sum.sum()/n;rows.append([label,scheme,n,len(t),t.kish_test.sum(),m2,m3,100*(m2-m3)/m2,100*(u2-u3)/u2,int((t.m3_sum<t.m2_sum).sum())])
b=pd.DataFrame(rows,columns=['weight','scheme','n','folds','kish_test_sum','m2','m3','gain_pct','gain_unweighted_pct','favorable']);b.to_csv(out/'summary.csv',index=False)
v=b.query("weight=='diag'").merge(ref,on='scheme');err=max(abs(v.m2_x-v.m2_y).max(),abs(v.m3_x-v.m3_y).max());assert err<1e-8
# descriptive pair products within identical fit (same test fold), centered per fold
p=oof.query("scheme=='cube60'").merge(d[['PGC','X','Y','Z']],on='PGC',validate='1:1');edges=np.array([0,10,20,30,40,60]);acc=np.zeros((2,5,7))
for _,t in p.groupby('block'):
 pos=t[['X','Y','Z']].to_numpy();ij=cKDTree(pos).query_pairs(60,output_type='ndarray');dist=np.linalg.norm(pos[ij[:,0]]-pos[ij[:,1]],axis=1);ix=np.searchsorted(edges,dist,side='right')-1
 for m,col in enumerate(['resid2_std','resid3_std']):
  vv=t[col].to_numpy();vv=vv-vv.mean();u,v=vv[ij[:,0]],vv[ij[:,1]]
  for k in range(5):
   ok=ix==k;u1,v1=u[ok],v[ok];acc[m,k]+=np.array([ok.sum(),(u1*v1).sum(),(u1*u1+v1*v1).sum(),(u1+v1).sum(),0,0,0])
res=[]
for m in range(2):
 for k in range(5):
  count,prod,sq,sm,*_=acc[m,k];mean=sm/(2*count);cov=prod/count-mean**2;var=sq/(2*count)-mean**2;res.append([f'M{m+2}',edges[k],edges[k+1],int(count),prod/count,cov/var])
pd.DataFrame(res,columns=['model','r_min','r_max','pairs','mean_product_centered_by_fold','symmetric_pair_corr']).to_csv(out/'residual_pairs.csv',index=False)
(out/'audit.json').write_text(json.dumps({'manifest_checks':len(checks),'n':N,'reproduction_max_abs':float(err),'weighted_configs':12,'weighted_positive':int((b.query("weight!='diag'").gain_pct>0).sum())},indent=2));print(b.to_string(index=False));print(pd.DataFrame(res).to_string(index=False));print('reproduction',err)
