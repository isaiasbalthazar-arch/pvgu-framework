import numpy as np,pandas as pd, scipy, json,hashlib,zipfile,io,sys
from pathlib import Path
from scipy.integrate import cumulative_trapezoid
from scipy.interpolate import CubicSpline
src=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(exist_ok=True)
with zipfile.ZipFile(src) as a:
 assert a.testzip() is None
 raw=a.read('CF4_All_Group_Velocities.csv'); audit=json.loads(a.read('CF4_auditoria.json'))
sha=hashlib.sha256(raw).hexdigest();assert sha==audit['sha256']
d=pd.read_csv(io.BytesIO(raw));d.columns=d.columns.str.replace('kcf4allvel.','',regex=False);d=d.rename(columns={'pgc':'PGC'});assert len(d)==38057 and d.PGC.is_unique
c=299792.458;H=74.6;om=.30
zg=np.linspace(0,.25,25001);chi_s=CubicSpline(zg,c/H*cumulative_trapezoid(1/np.sqrt(om*(1+zg)**3+1-om),zg,initial=0))
def mu(z):return 25+5*np.log10((1+z)*chi_s(z))
z=d.Vcmb.to_numpy()/c;ed=d.eDM.to_numpy();m=(z>=.015)&(z<.08)&(ed>0)&np.isfinite(ed)&np.isfinite(d.DMzp)&np.isfinite(d.glon)&np.isfinite(d.glat)
d=d.loc[m].copy().reset_index(drop=True);z=z[m];ed=ed[m];chi=chi_s(z);l=np.deg2rad(d.glon.to_numpy());b=np.deg2rad(d.glat.to_numpy());x=np.cos(b)*np.cos(l);y=np.cos(b)*np.sin(l);zz=np.sin(b);n=np.column_stack([x,y,zz]);q=np.column_stack([x*x-zz*zz,y*y-zz*zz,2*x*y,2*x*zz,2*y*zz]);g=5/np.log(10)*(1+(1+z)*chi_s(z,1)/chi)/c
r=d.DMzp.to_numpy()-mu(z)
# standardized parameter basis: dipole in 100 km/s, shear in 1 percent H0
B=-g[:,None]*100*n;Q=-g[:,None]*(.01*H*chi[:,None])*q
angular=np.minimum((d.glon.to_numpy()%360//90).astype(int),3)+4*np.clip(np.floor((zz+1)*1.5).astype(int),0,2)
radial=np.digitize(z,[.025,.04,.06]);rows=[];fits=[];summ=[];pred=[]
for label,sig,extra,restrict in [('nominal',250,False,False),('sigma500',500,False,False),('nuisance',250,True,False),('restricted',250,False,True)]:
 sel=(z>=.02)&(z<.06) if restrict else np.ones(len(z),bool)
 X0=np.column_stack([np.ones(len(z)),(z-.04)/.02,(zz>0).astype(float)]) if extra else np.ones((len(z),1))
 Xs=[X0,np.column_stack([X0,B]),np.column_stack([X0,B,Q])];s=np.sqrt(ed**2+(g*sig)**2)
 for k,X in enumerate(Xs):
  a=X[sel]/s[sel,None];coeff=np.linalg.lstsq(a,r[sel]/s[sel],rcond=None)[0];fits.append(dict(config=label,model=k,n=int(sel.sum()),cond=float(np.linalg.cond(a)),params=json.dumps(coeff.tolist()),chi2=float(np.sum(((r[sel]-X[sel]@coeff)/s[sel])**2))))
  if label=='nominal' and k==2:
   v=-((B@coeff[-8:-5]+Q@coeff[-5:])/g);zc=(1+z)/(1+v/c)-1;assert np.all(zc>0)
   linerr=np.abs(mu(zc)-mu(z)+g*v);linear=dict(max_v=float(np.max(np.abs(v))),median=float(np.median(linerr)),p95=float(np.quantile(linerr,.95)),maximum=float(linerr.max()))
   injection=np.linspace(.01,.09,X.shape[1]);recovery=np.linalg.lstsq(a,(X[sel]@injection)/s[sel],rcond=None)[0];inj=float(np.max(np.abs(injection-recovery)))
 for scheme,block in [('angular',angular),('radial',radial)]:
  if restrict and scheme=='radial':continue
  local=[]
  for f in np.unique(block[sel]):
   test=sel&(block==f);train=sel&(block!=f);err=[];conds=[]
   for X in Xs:
    a=X[train]/s[train,None];coef,_,rank,_=np.linalg.lstsq(a,r[train]/s[train],rcond=None);assert rank==X.shape[1];conds.append(float(np.linalg.cond(a)));err.append(((r[test]-X[test]@coef)/s[test])**2)
   record=dict(config=label,scheme=scheme,fold=int(f),n=int(test.sum()),m0=float(err[0].sum()),m1=float(err[1].sum()),m2=float(err[2].sum()),cond_m2=conds[2]);rows.append(record);local.append(record)
  a=pd.DataFrame(local);N=int(a.n.sum());summ.append(dict(config=label,scheme=scheme,n=N,folds=len(a),m0=a.m0.sum()/N,m1=a.m1.sum()/N,m2=a.m2.sum()/N,delta_01=(a.m0-a.m1).sum()/N,delta_12=(a.m1-a.m2).sum()/N,favorable_12=int((a.m1>a.m2).sum()),maxcond=a.cond_m2.max()))
pd.DataFrame(rows).to_csv(out/'folds.csv',index=False);pd.DataFrame(fits).to_csv(out/'fits.csv',index=False);pd.DataFrame(summ).to_csv(out/'summary.csv',index=False)
pd.DataFrame(dict(PGC=d.PGC,z=z,mu_obs=d.DMzp,mu_ref=mu(z),sigma_mu=ed,residual=r,g=g,angular_block=angular,radial_block=radial)).to_csv(out/'observables.csv',index=False)
meta=dict(sha256=sha,n_total=38057,n_selected=len(d),zero_error_all=int((pd.read_csv(io.BytesIO(raw))["kcf4allvel.eDM"]==0).sum()),linearization=linear,injection_max_abs=inj,numpy=np.__version__,pandas=pd.__version__,scipy=scipy.__version__);(out/'audit.json').write_text(json.dumps(meta,indent=2));print(json.dumps(meta,indent=2));print(pd.DataFrame(summ).to_string(index=False));print(pd.DataFrame(fits).to_string(index=False))
