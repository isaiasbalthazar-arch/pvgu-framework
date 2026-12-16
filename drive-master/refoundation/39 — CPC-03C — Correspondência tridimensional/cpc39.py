import numpy as np,pandas as pd,pathlib as pl,tarfile,shutil,hashlib,zipfile,sys,json
from scipy import fft,ndimage as ndi,integrate as integ,stats
from scipy.special import xlogy
base=pl.Path(sys.argv[1]);out=pl.Path(sys.argv[2]);inp=base/'cpc39_inputs';inp.mkdir(exist_ok=True)
with zipfile.ZipFile(base/'files/PVGU_CPC03_Saneamento01.zip') as z:
 hist=pd.read_csv(z.open('paired.csv'));land=pd.read_csv(z.open('landmarks_input.csv'));A=np.loadtxt(z.open('rotation.csv'),delimiter=',');audit=pd.read_csv(z.open('input_audit.csv'))
paths={r.file:base/r.file if r.file.startswith('borg') else base/'files'/(r.file+'.bin') for r in audit.itertuples()}
for r in audit.itertuples():
 p=paths[r.file];h=hashlib.new(r.algorithm)
 with p.open('rb') as f:
  for chunk in iter(lambda:f.read(2**20),b''):h.update(chunk)
 assert h.hexdigest()==r.hash and p.stat().st_size==r.bytes
 audit.loc[audit.file==r.file,'verified']=True
audit.to_csv(out/'input_audit.csv',index=False)
for k in ['density','tweb']:
 p=inp/f'borg_sdss_{k}.npz'
 if not p.exists():
  with tarfile.open(base/f'borg_sdss_{k}.tar.gz') as t,t.extractfile(p.name) as s,p.open('wb') as d:shutil.copyfileobj(s,d)
d=np.load(inp/'borg_sdss_density.npz');t=np.load(inp/'borg_sdss_tweb.npz');b=d['mean'];ranges=d['ranges'];assert np.array_equal(ranges,t['ranges']);origin=ranges[::2];dx=750/256;dc=1000/128
cf=np.fromfile(paths['CF4_new_128-z008_delta(1).fits'],dtype='>f4',offset=2880,count=128**3).reshape((128,)*3).astype('float32')
assert np.max(abs(A@A.T-np.eye(3)))<1e-12
kl=np.zeros_like(b);ps=np.zeros_like(b)
for k,p in zip(['voids','sheets','filaments','clusters'],[.14261,.59561,.24980,.01198]):
 v=t[k].astype('float32');kl+=xlogy(v,v/p)/np.log(2);ps+=v;del v
(out/'audit.json').write_text(json.dumps({'ranges':ranges.tolist(),'max_probability_sum_error':float(np.max(np.abs(ps-1))),'finite_density':bool(np.isfinite(b).all() and np.isfinite(cf).all()),'rotation_orthogonality':float(np.max(abs(A@A.T-np.eye(3))))},indent=2));del ps
convs={'old_ZYX_63.5':('ZYX',63.5),'ZYX_64':('ZYX',64),'XYZ_63.5':('XYZ',63.5),'new_XYZ_64':('XYZ',64)}
def indices(xyz,c):
 if c=='BORG':return ((xyz-origin)/dx-.5)[:,::-1].T
 order,offset=convs[c];p=xyz@A.T/dc+offset;return (p[:,::-1] if order=='ZYX' else p).T
def sample(f,xyz,c):return ndi.map_coordinates(f,indices(xyz,c),order=1,mode='constant',cval=np.nan,prefilter=False)
def prep(a,step):
 D=fft.rfftn(a,workers=2);n=a.shape[0];D[0,0,0]=0;D[n//2,:,:]=0;D[:,n//2,:]=0;D[:,:,-1]=0
 k=2*np.pi*fft.fftfreq(n,d=step).astype('float32');kr=2*np.pi*fft.rfftfreq(n,d=step).astype('float32');ks=[k[:,None,None],k[None,:,None],kr[None,None,:]]
 return D,ks,sum(v*v for v in ks)
Db,kb,kb2=prep(b,dx);Dc,kc,kc2=prep(cf,dc)
iz,iy,ix=np.where(kl[::2,::2,::2]>=.1);sel=(iz*2,iy*2,ix*2);xyz=origin+(np.stack([ix,iy,iz],axis=1)*2+.5)*dx;kval=kl[sel];rad=np.linalg.norm(xyz,axis=1);margin=np.minimum(xyz-origin,origin+750-xyz).min(axis=1);octant=(xyz[:,0]>=0)*4+(xyz[:,1]>=0)*2+(xyz[:,2]>=0)
nvec=xyz/np.maximum(rad[:,None],1e-10);nvb=nvec[:,::-1];nvc=nvec@A.T
def tensor(D,ks,k2,shape,coord,pts_n,native=False):
 Q=np.zeros(shape,np.float32);proj=np.zeros(len(xyz),np.float64);den=k2.copy();den[0,0,0]=1
 for i in range(3):
  for j in range(i,3):
   K=ks[i]*ks[j]/den-(1/3 if i==j else 0);s=fft.irfftn(D*K,s=shape,workers=2);weight=1 if i==j else 2;Q+=1.5*weight*s*s
   p=s[sel] if native else sample(s,xyz,coord);proj+=weight*pts_n[:,i]*pts_n[:,j]*p
 return Q[sel] if native else sample(Q,xyz,coord),proj,float(Q.mean())
def metrics(x,y,rank=True):
 return {'n':len(x),'pearson':np.corrcoef(x,y)[0,1],'spearman':stats.spearmanr(x,y).statistic if rank else np.nan,'sign_agreement':np.mean(np.sign(x)==np.sign(y)),'rms':np.sqrt(np.mean((x-y)**2)),'mean_borg':np.mean(x),'mean_cf4':np.mean(y),'slope':np.cov(x,y)[0,1]/np.var(x,ddof=1)}
rows=[];blocks=[];lms=[];tens=[];ident=[]
off=np.array(np.meshgrid(*[np.arange(-40,41,4)]*3,indexing='ij')).reshape(3,-1).T;rr=np.linalg.norm(off,axis=1);shell=off[(rr>=20)&(rr<=40)]
for R in [8,16,24]:
 B=Db*np.exp(-.5*R*R*kb2);C=Dc*np.exp(-.5*R*R*kc2);bs=fft.irfftn(B,s=b.shape,workers=2);cs=fft.irfftn(C,s=cf.shape,workers=2);bv=bs[sel];cv={c:sample(cs,xyz,c) for c in convs};finite=np.logical_and.reduce([np.isfinite(v) for v in cv.values()]);qB,pB,qmB=tensor(B,kb,kb2,b.shape,'BORG',nvb,True);qC,pC,qmC=tensor(C,kc,kc2,cf.shape,'new_XYZ_64',nvc);ident.append(dict(R=R,BORG_Q_mean=qmB,BORG_delta_var=float(np.var(bs)),CF4_Q_mean=qmC,CF4_delta_var=float(np.var(cs))))
 for rmax in [200,300]:
  for klmin in [.1,.5]:
   m=(rad<=rmax)&(margin>=3*R)&(kval>=klmin)&finite
   for c,v in cv.items():rows.append(dict(R=R,rmax=rmax,KLmin=klmin,convention=c,**metrics(bv[m],v[m])))
   for name,x,y in [('Q',qB,qC),('S_nn',pB,pC)]:tens.append(dict(R=R,rmax=rmax,KLmin=klmin,diagnostic=name,**metrics(x[m],y[m])))
   for o in range(8):
    for kind,mb in [('octant',m&(octant==o)),('leave_octant',m&(octant!=o))]:
     if mb.sum()<30:continue
     for c in ['old_ZYX_63.5','new_XYZ_64']:blocks.append(dict(R=R,rmax=rmax,KLmin=klmin,block_type=kind,block=o,convention=c,**metrics(bv[mb],cv[c][mb],False)))
   for lo,hi in [(0,100),(100,200),(200,300)]:
    mb=m&(rad>lo)&(rad<=hi)
    if mb.sum()<30:continue
    for c in ['old_ZYX_63.5','new_XYZ_64']:blocks.append(dict(R=R,rmax=rmax,KLmin=klmin,block_type='radial',block=f'{lo}-{hi}',convention=c,**metrics(bv[mb],cv[c][mb],False)))
 for l in land.itertuples():
  ra,de=np.deg2rad([l.ra_deg,l.dec_deg]);dist=2997.92458*integ.quad(lambda z:1/np.sqrt(.3*(1+z)**3+.7),0,l.z)[0];p=dist*np.array([np.cos(de)*np.cos(ra),np.cos(de)*np.sin(ra),np.sin(de)])
  for name,f in [('BORG',bs),('old_ZYX_63.5',cs),('new_XYZ_64',cs)]:
   cen=float(sample(f,p[None,:],name)[0]);sh=sample(f,p+shell,name);med=np.nanmedian(sh);lms.append(dict(name=l.name,R=R,convention=name,center=cen,shell_median=med,center_minus_shell=cen-med))
 print('finished',R,flush=True)
res=pd.DataFrame(rows);res.to_csv(out/'paired.csv',index=False);pd.DataFrame(blocks).to_csv(out/'blocks.csv',index=False);pd.DataFrame(tens).to_csv(out/'tensor.csv',index=False);pd.DataFrame(ident).to_csv(out/'tensor_checks.csv',index=False);lm=pd.DataFrame(lms);lm.to_csv(out/'landmarks.csv',index=False)
repro=hist.merge(res[res.convention=='old_ZYX_63.5'],on=['R','rmax','KLmin'],suffixes=('_archived','_new'));repro['n_diff']=repro.n_new-repro.n_archived
for k in ['pearson','sign_agreement']:repro[k+'_abs_error']=abs(repro[k+'_new']-repro[k+'_archived'])
repro.to_csv(out/'reproduction.csv',index=False)
print(res[['R','rmax','KLmin','convention','n','pearson','sign_agreement']].to_string(index=False));print('reproduction max errors',repro[['n_diff','pearson_abs_error','sign_agreement_abs_error']].abs().max().to_dict());print('landmarks',lm.groupby(['R','convention']).center.agg(lambda x:(x>0).sum()));print(pd.DataFrame(tens)[['R','rmax','KLmin','diagnostic','pearson','spearman','sign_agreement']].to_string(index=False))
