import sys, pathlib, numpy as np, csv, hashlib
from scipy import fft, ndimage
from scipy.special import xlogy
from scipy.stats import spearmanr
p=pathlib.Path('/mnt/data'); o=p/'r015'; sys.path.insert(0,str(p/'transition_audit'))
from transitions import spectral,read_primary,boundary,grad,stats,border_mask
from fast_stats import stats

def save(name,rows):
 with (o/("v2_"+name)).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def corr(a,b): return float(np.corrcoef(a,b)[0,1])
def qrat(a): return float(np.quantile(a,.9)/np.quantile(a,.1))
def sgmat():
 M=np.array([[-.0548755604162154,-.8734370902348850,-.4838350155487132],[.4941094278755837,-.4448296299600112,.7469822444972189],[-.8676661490190047,-.1980763734312015,.4559837761750669]])
 def v(l,b):l,b=np.deg2rad([l,b]);return np.array([np.cos(b)*np.cos(l),np.cos(b)*np.sin(l),np.sin(b)])
 x,z=v(137.37,0),v(47.37,6.32); y=np.cross(z,x);return np.stack([x,y,z])@M

def main():
 d=np.load(p/'transition_audit/borg_sdss_density.npz');t=np.load(p/'transition_audit/borg_sdss_tweb.npz');v=np.load(o/'input/borg_sdss_velocity.npz'); assert np.array_equal(d['ranges'],v['ranges']) and np.array_equal(t['ranges'],d['ranges']);print('ranges',d['ranges'],flush=True)
 a=d['mean'].astype('f4'); N=256;dx=750/N; step=2; ds=dx*step
 # validation includes all six arrays
 val=[]; vf=[]
 for k in ['vz_mean','vy_mean','vx_mean','vz_var','vy_var','vx_var']:
  b=v[k];assert b.shape==a.shape and np.isfinite(b).all();val.append(dict(key=k,min=float(b.min()),max=float(b.max()),mean=float(b.mean(dtype='f8'))));
  if k.endswith('_var'):assert b.min()>=0
  else:
   ff=fft.rfftn(b.astype('f4'),workers=2);ff[N//2,:,:]=0;ff[:,N//2,:]=0;ff[:,:,-1]=0;vf.append(ff)
  del b
 save('velocity_validation.csv',val)
 kl=np.zeros((128,)*3,'f4');pv=None
 for n,pr in zip(['voids','sheets','filaments','clusters'],[.14261,.59561,.24980,.01198]):
  b=t[n][::2,::2,::2].astype('f4');kl+=xlogy(b,b/pr)/np.log(2)
  if n=='voids':pv=b.copy()
 k=2*np.pi*fft.fftfreq(N,d=dx).astype('f4'); K=[k[:,None,None],k[None,:,None],2*np.pi*fft.rfftfreq(N,d=dx).astype('f4')[None,None,:]];k2=sum(x*x for x in K)
 # CF grid locations, common mask defined without fitting
 cf=read_primary(p/'CF4_new_128-z008_delta(1).fits'); cg=7.8125;u=(np.arange(128,dtype='f4')+.5-64)*cg
 zz,yy,xx=np.meshgrid(u,u,u,indexing='ij'); SG=np.stack([xx,yy,zz]); rot=sgmat();print('rotation',rot,'orthogonality',np.max(abs(rot@rot.T-np.eye(3))),flush=True)
 np.savetxt(o/'equatorial_to_sg.csv',rot,delimiter=',')
 coords=[]
 for shift in [0,.5]:
  eq=np.einsum('ij,j...->i...',rot.T,SG+shift*cg).astype('f4');r=np.sqrt(np.sum(eq*eq,axis=0)); idx=np.stack([(eq[2]+50)/ds,(eq[1]+375)/ds,(eq[0]+700)/ds])-.25 # native cell centers at dx/2, subsampled stride 2
  kli=ndimage.map_coordinates(kl,idx,order=1,mode='constant',cval=-1);coords.append((shift,idx,r,kli))
 del SG,xx,yy,zz
 cb={R:(s,q) for R,s,q in spectral(cf,cg,[16,24])}
 dyn=[]; trans=[]; blocks=[]; pairs=[]; pairtrans=[]; pairblocks=[]
 for R,s,q in spectral(a,dx,[16,24],step):
  if R in [8,16]:
   # gradient matrix in array axes z,y,x; normalization 100 km/s per h^-1 Mpc
   filt=np.exp(-.5*R*R*k2);th=np.zeros_like(s);sq=np.zeros_like(s);curl2=np.zeros_like(s); G={}
   for i in range(3):
    for j in range(3): G[i,j]=fft.irfftn(vf[i]*(1j*K[j]*filt/100),s=a.shape,workers=2)[::2,::2,::2].copy()
   for i in range(3):th+=G[i,i]
   for i in range(3):
    sq+=1.5*(G[i,i]-th/3)**2
    for j in range(i+1,3):sq+=3*((G[i,j]+G[j,i])/2)**2;curl2+=(G[i,j]-G[j,i])**2
   mask=border_mask(s.shape,int(np.ceil(3*R/ds)))&(kl>=.5); x=s[mask];y=th[mask];slope=float(np.dot(x.astype('f8'),y.astype('f8'))/np.dot(x.astype('f8'),x.astype('f8')));res=y-slope*x;bd=boundary(s>=0)&mask;bv=boundary(th>=0)&mask
   dyn.append(dict(R=R,n=int(mask.sum()),pearson=corr(x,y),slope_no_intercept=slope,relative_rms_residual=float(np.sqrt(np.mean(res**2)/np.mean(y**2))),sign_agreement=float(np.mean((x>=0)==(y<=0))),jaccard=float((bd&bv).sum()/(bd|bv).sum()),density_boundary=int(bd.sum()),velocity_boundary=int(bv.sum()),q_qv_corr=corr(q[mask],sq[mask]),curl_rms=float(np.sqrt(np.mean(curl2[mask]))),div_rms=float(np.sqrt(np.mean(y**2)))))
   gd=grad(s,ds);gq=grad(q,ds)
   for name,sg in [('div=0',th>=0),('delta=0',s>=0),('Pvoid>=.5',pv>=.5)]:
    r,b=stats('BORG04',R,name,s,gd,gq,sq,sg,mask);trans+=r;blocks+=b
   del G,filt,th,sq,curl2
   print('BORG04',dyn[-1],flush=True)
  cs,cq=cb[R]
  for shift,idx,r,kli in coords:
   bs=ndimage.map_coordinates(s,idx,order=1,mode='constant',cval=np.nan);bq=ndimage.map_coordinates(q,idx,order=1,mode='constant',cval=np.nan)
   # gradients on common grid; exclude nonfinite gradient halo
   gbs=grad(bs,cg);gbq=grad(bq,cg);gcs=grad(cs,cg);gcq=grad(cq,cg)
   common=(r<=300)&border_mask(cs.shape,int(np.ceil(3*R/cg)))&np.all((idx>=3*R/ds)&(idx<127-3*R/ds),axis=0)&np.isfinite(gbs)&np.isfinite(gbq)
   for cut in [.1,.5]:
    m=common&(kli>=cut); x=bs[m];y=cs[m];b=boundary(bs>=0)&m;c=boundary(cs>=0)&m
    if m.sum()<100:continue
    pairs.append(dict(R=R,shift_cells=shift,KL=cut,n=int(m.sum()),density_pearson=corr(x,y),Q_pearson=corr(bq[m],cq[m]),Q_spearman=float(spearmanr(bq[m],cq[m]).statistic),density_sign_agreement=float(np.mean((x>=0)==(y>=0))),boundary_jaccard=float((b&c).sum()/(b|c).sum()),borg_density_std=float(x.std()),cf_density_std=float(y.std()),borg_Q_median=float(np.median(bq[m])),cf_Q_median=float(np.median(cq[m]))))
    if shift==0:
     for tag,dd,gg,qq,gqq in [('BORG-paired',bs,gbs,bq,gbq),('CF4-paired',cs,gcs,cq,gcq)]:
      # no NaN cast warnings outside common mask; no effect on valid comparisons
      dd=np.nan_to_num(dd,nan=0);gg=np.nan_to_num(gg,nan=0);qq=np.nan_to_num(qq,nan=0);gqq=np.nan_to_num(gqq,nan=0)
      rr,bb=stats(tag,R,f'delta=0 KL>={cut}',dd,gg,gqq,qq,dd>=0,m);pairtrans+=rr;pairblocks+=bb
   print('pairs',R,shift,pairs[-1],flush=True)
  save('borg04_dynamics.csv',dyn);save('borg04_interfaces.csv',trans);save('borg04_blocks.csv',blocks);save('cf4_03_pairs.csv',pairs);save('cf4_03_interfaces.csv',pairtrans);save('cf4_03_blocks.csv',pairblocks)
if __name__=='__main__':main()
