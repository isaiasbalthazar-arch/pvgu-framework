import numpy as np, pandas as pd, tarfile, shutil, pathlib, hashlib
from scipy import fft, ndimage as ndi, integrate as integ
from scipy.special import xlogy
base=pathlib.Path('/mnt/data'); out=base/'cpc03'
for k in ['density','tweb']:
 p=out/f'borg_sdss_{k}.npz'
 if not p.exists():
  with tarfile.open(base/f'borg_sdss_{k}.tar.gz') as t,t.extractfile(p.name) as s,p.open('wb') as d: shutil.copyfileobj(s,d)
d=np.load(out/'borg_sdss_density.npz'); t=np.load(out/'borg_sdss_tweb.npz')
b=d['mean']; ranges=d['ranges']; assert np.array_equal(ranges,t['ranges'])
origin=ranges[::2]; dx=750/256
cf=np.fromfile(base/'CF4_new_128-z008_delta(1).fits',dtype='>f4',offset=2880,count=128**3).reshape((128,)*3).astype('float32')
A=np.loadtxt(out/'rotation.csv',delimiter=',')
assert np.max(abs(A@A.T-np.eye(3)))<1e-12
kl=np.zeros_like(b)
for k,p in zip(['voids','sheets','filaments','clusters'],[.14261,.59561,.24980,.01198]):
 v=t[k].astype('float32'); kl+=xlogy(v,v/p)/np.log(2); del v
def ix(xyz,which):
 return ((xyz-origin)/dx-.5)[:,::-1].T if which=='BORG' else ((xyz@A.T+500)/(1000/128)-.5)[:,::-1].T
def sample(field,xyz,which):
 return ndi.map_coordinates(field,ix(xyz,which),order=1,mode='constant',cval=np.nan,prefilter=False)
def prep(a,step):
 D=fft.rfftn(a,workers=2); n=a.shape[0]
 D[0,0,0]=0; D[n//2,:,:]=0;D[:,n//2,:]=0;D[:,:,-1]=0
 k=2*np.pi*fft.fftfreq(n,d=step).astype('float32');kr=2*np.pi*fft.rfftfreq(n,d=step).astype('float32')
 return D,k[:,None,None]**2+k[None,:,None]**2+kr[None,None,:]**2
Db,kb=prep(b,dx); Dc,kc=prep(cf,1000/128)
# fixed sample of native BORG voxels
iz,iy,ixx=np.where(kl[::2,::2,::2]>=.1)
indices=np.stack([ixx,iy,iz],axis=1)*2
xyz=origin+(indices+.5)*dx
kval=kl[iz*2,iy*2,ixx*2]; rad=np.linalg.norm(xyz,axis=1)
margin=np.minimum(xyz-origin,origin+750-xyz).min(axis=1)
off=np.array(np.meshgrid(*[np.arange(-40,41,4)]*3,indexing='ij')).reshape(3,-1).T
rr=np.linalg.norm(off,axis=1); shell=off[(rr>=20)&(rr<=40)]; sphere=off[rr<=20]
land=pd.read_csv(out/'landmarks_input.csv')
rows=[]; corr=[]
for R in [8,16,24]:
 bs=fft.irfftn(Db*np.exp(-.5*R*R*kb),s=b.shape,workers=2); cs=fft.irfftn(Dc*np.exp(-.5*R*R*kc),s=cf.shape,workers=2)
 cb=bs[iz*2,iy*2,ixx*2]; cc=sample(cs,xyz,'CF4')
 for rmax in [200,300]:
  for klmin in [.1,.5]:
   m=(rad<=rmax)&(margin>=3*R)&(kval>=klmin)&np.isfinite(cc)
   x,y=cb[m],cc[m]; corr.append(dict(R=R,rmax=rmax,KLmin=klmin,n=len(x),pearson=np.corrcoef(x,y)[0,1],sign_agreement=np.mean(np.sign(x)==np.sign(y))))
 for l in land.itertuples():
  ra,dec=np.deg2rad([l.ra_deg,l.dec_deg]); dist=2997.92458*integ.quad(lambda z:1/np.sqrt(.3*(1+z)**3+.7),0,l.z)[0]
  p=dist*np.array([np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)])
  for name,f in [('BORG',bs),('CF4',cs)]:
   cen=float(sample(f,p[None,:],name)[0]); sh=sample(f,p+shell,name); sp=sample(f,p+sphere,name)
   kv=float(sample(kl,p[None,:],'BORG')[0])
   med=np.nanmedian(sh); j=np.nanargmax(sp)
   rows.append(dict(name=l.name,R=R,map=name,distance=dist,x=p[0],y=p[1],z=p[2],KL_center=kv,center=cen,shell_median=med,center_minus_shell=cen-med,shell_percentile=np.nanmean(sh[np.isfinite(sh)]<=cen),peak_offset=np.linalg.norm(sphere[j]),peak_value=sp[j],shell_valid=np.isfinite(sh).mean()))
pd.DataFrame(rows).to_csv(out/'landmarks.csv',index=False)
pd.DataFrame(corr).to_csv(out/'paired.csv',index=False)
