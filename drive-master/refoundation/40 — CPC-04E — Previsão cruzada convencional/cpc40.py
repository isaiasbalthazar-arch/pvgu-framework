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
from scipy import fft,ndimage as ndi
from scipy.special import xlogy
from scipy.spatial import cKDTree
import tarfile,shutil
base=src.parent
checks=[]
for name,expected in [('borg_sdss_density.tar.gz','b9ccf0a1703c9a33b970538111576279da4cbc8c1104272dae53015c500acdc4'),('borg_sdss_tweb.tar.gz','0a182385d580107a66224ab56748ee1a564b205f6001c81b6bec181e87f99239')]:
 p=base/name;actual=hashlib.file_digest(p.open('rb'),'sha256').hexdigest();assert actual==expected;checks.append((name,actual)); npz=name.replace('.tar.gz','.npz');path=out/npz
 with tarfile.open(p) as t,t.extractfile(npz) as s,path.open('wb') as dest:shutil.copyfileobj(s,dest)
pd.DataFrame(checks+[(src.name+':CSV',sha)],columns=['file','sha256']).to_csv(out/'input_audit.csv',index=False)
a,de=np.deg2rad(d.RA),np.deg2rad(d.DE);neq=np.column_stack([np.cos(de)*np.cos(a),np.cos(de)*np.sin(a),np.sin(de)]);xyz=(H/100)*chi[:,None]*neq
b=np.load(out/'borg_sdss_density.npz');t=np.load(out/'borg_sdss_tweb.npz');delta=b['mean'];origin=b['ranges'][::2];assert np.array_equal(b['ranges'],t['ranges']);dx=750/256
kl=np.zeros_like(delta)
for k,p in zip(['voids','sheets','filaments','clusters'],[.14261,.59561,.24980,.01198]):
 v=t[k];kl+=xlogy(v,v/p)/np.log(2);del v
idx=((xyz-origin)/dx-.5)[:,::-1].T
sample=lambda a:ndi.map_coordinates(a,idx,order=1,mode='constant',cval=np.nan,prefilter=False)
KL=sample(kl);del kl
sel=(np.linalg.norm(xyz,axis=1)<=200)&(np.minimum(xyz-origin,origin+750-xyz).min(axis=1)>=72)&(KL>=.1)
print('counts',len(d),sel.sum(),(sel&(KL>=.5)).sum(),flush=True)
idx=idx[:,sel];d=d[sel].reset_index(drop=True);z,ed,chi,n,neq,xyz,KL,r,g,q,angular,zz=[v[sel] for v in [z,ed,chi,n,neq,xyz,KL,r,g,q,angular,zz]]
D=fft.rfftn(delta,workers=2);N=delta.shape[0];D[0,0,0]=0;D[N//2,:,:]=0;D[:,N//2,:]=0;D[:,:,-1]=0
k=2*np.pi*fft.fftfreq(N,d=dx).astype('float32');kr=2*np.pi*fft.rfftfreq(N,d=dx).astype('float32');ks=[k[:,None,None],k[None,:,None],kr[None,None,:]];k2=sum(v*v for v in ks);k2[0,0,0]=1
vel={};checks=[]
for R in [8,16,24]:
 F=D*np.exp(-.5*R*R*k2);vr=np.zeros(len(d));div=np.zeros_like(F);factor=100*om**.55
 for i,ki in enumerate(ks):
  Vi=1j*factor*ki*F/k2;div+=1j*ki*Vi;v=fft.irfftn(Vi,s=delta.shape,workers=2);vr+=sample(v)*neq[:,2-i];del v,Vi
 err=np.linalg.norm(div+factor*F)/np.linalg.norm(factor*F);assert err<1e-6;checks.append(dict(R=R,continuity_relative_error=float(err),vr_std=float(np.std(vr)),vr_max=float(np.max(abs(vr)))));vel[R]=vr;print(checks[-1],flush=True)
def cube(size):return np.unique(np.floor(xyz/size).astype(int),axis=0,return_inverse=True)[1]
schemes={'angular':angular,'radial':np.digitize(z,[.025,.04,.06]),'cube40':cube(40),'cube60':cube(60)}
rows=[];summ=[];skips=[]
for label,R,KLmin,sig,dop in [('nominal',16,.5,250,False),('R8',8,.5,250,False),('R24',24,.5,250,False),('KL01',16,.1,250,False),('sigma500',16,.5,500,False),('doppler',16,.5,250,True)]:
 sel=KL>=KLmin;gg=g-10/(np.log(10)*c) if dop else g;s=np.sqrt(ed**2+(gg*sig)**2)
 X=np.column_stack([np.ones(len(d)),-gg[:,None]*100*n,-gg[:,None]*(.01*H*chi[:,None])*q]);w=-gg*vel[R];Y=np.column_stack([X,w]);
 for scheme,block in schemes.items():
  local=[]
  for bno in np.unique(block[sel]):
   test=sel&(block==bno);train=sel&(block!=bno)
   if test.sum()<30:skips.append([label,scheme,bno,test.sum(),'small']);continue
   if scheme.startswith('cube'):
    dist=cKDTree(xyz[test]).query(xyz[train],k=1)[0];train[np.flatnonzero(train)[dist<16]]=False
   a=X[train]/s[train,None];ay=Y[train]/s[train,None]
   if np.linalg.matrix_rank(ay)<Y.shape[1] or train.sum()<100:skips.append([label,scheme,bno,test.sum(),'rank/train']);continue
   coef=np.linalg.lstsq(a,r[train]/s[train],rcond=None)[0];fix=np.linalg.lstsq(a,(r[train]-w[train])/s[train],rcond=None)[0];free=np.linalg.lstsq(ay,r[train]/s[train],rcond=None)[0]
   e=[np.sum(((r[test]-pred)/s[test])**2) for pred in [X[test]@coef,X[test]@fix+w[test],Y[test]@free]]
   rec=dict(config=label,scheme=scheme,block=int(bno),n=int(test.sum()),ntrain=int(train.sum()),m2=e[0],m3=e[1],m4=e[2],amplitude=free[-1],condition=float(np.linalg.cond(ay)));rows.append(rec);local.append(rec)
  a=pd.DataFrame(local)
  if a.empty:continue
  nt=a.n.sum();v=a[['m2','m3','m4']].sum()/nt
  summ.append(dict(config=label,scheme=scheme,n_selected=int(sel.sum()),n_test=int(nt),folds=len(a),m2=v.m2,m3=v.m3,m4=v.m4,gain_fixed_pct=(v.m2-v.m3)/v.m2*100,gain_free_pct=(v.m2-v.m4)/v.m2*100,favorable_fixed=int((a.m3<a.m2).sum()),favorable_free=int((a.m4<a.m2).sum()),amp_median=a.amplitude.median(),amp_min=a.amplitude.min(),amp_max=a.amplitude.max(),max_condition=a.condition.max()))
 design=Y[sel]/s[sel,None];inj=np.linspace(.01,.1,Y.shape[1]);err=np.max(abs(np.linalg.lstsq(design,(Y[sel]@inj)/s[sel],rcond=None)[0]-inj));print('injection',label,np.linalg.matrix_rank(design),design.shape[1],err,flush=True)
pd.DataFrame(rows).to_csv(out/'folds.csv',index=False);pd.DataFrame(summ).to_csv(out/'summary.csv',index=False);pd.DataFrame(checks).to_csv(out/'checks.csv',index=False);pd.DataFrame(skips,columns=['config','scheme','block','n','reason']).to_csv(out/'skips.csv',index=False)
pd.DataFrame(dict(PGC=d.PGC,z=z,mu_obs=d.DMzp,eDM=ed,mu_ref=mu(z),KL=KL,X=xyz[:,0],Y=xyz[:,1],Z=xyz[:,2],v_R8=vel[8],v_R16=vel[16],v_R24=vel[24])).to_csv(out/'observables.csv',index=False)
print(pd.DataFrame(summ).to_string(index=False));print('versions',np.__version__,pd.__version__,scipy.__version__)
