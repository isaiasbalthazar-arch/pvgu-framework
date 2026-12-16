import numpy as np,pandas as pd,zipfile,hashlib,io,sys
from pathlib import Path
from scipy import fft,ndimage as ndi,integrate
out=Path(__file__).parent; root=Path(sys.argv[1]); cat=Path(sys.argv[2]);dx=1000/128
with zipfile.ZipFile(cat) as z:
 assert z.testzip() is None
 raw=z.read('CF4_All_Group_Velocities.csv')
 assert hashlib.sha256(raw).hexdigest()=='d1a658b6d76e571b6f33eb3aab47ccc8344b7b3c43f8c794110aaf34693a5484'
 df=pd.read_csv(io.BytesIO(raw));df.columns=df.columns.str.replace('kcf4allvel.','',regex=False)
assert len(df)==38057
z=np.linspace(0,0.5,50001); chi=2997.92458*integrate.cumulative_trapezoid(1/np.sqrt(.3*(1+z)**3+.7),z,initial=0)
rc=np.interp(df.Vcmb/299792.458,z,chi,left=np.nan,right=np.nan)
rd=np.interp(10**((df.DMzp-25)/5)*.746,(1+z)*chi,chi,left=np.nan,right=np.nan)
l,b=np.deg2rad(df.sgl),np.deg2rad(df.sgb);dirs=np.array([np.cos(b)*np.cos(l),np.cos(b)*np.sin(l),np.sin(b)]).T
cell=np.clip(np.floor((np.sin(np.deg2rad(df.glat))+1)*3),0,5).astype(int)*12+np.floor((df.glon%360)/30).astype(int)
f=np.fromfile(root/'CF4_new_128-z008_delta(1).fits.bin',dtype='>f4',offset=2880,count=128**3).reshape((128,)*3).astype('float32');D=fft.rfftn(f,workers=2);D[0,0,0]=0;D[64,:,:]=0;D[:,64,:]=0;D[:,:,-1]=0
k=2*np.pi*fft.fftfreq(128,d=dx).astype('float32');kr=2*np.pi*fft.rfftfreq(128,d=dx).astype('float32');k2=k[:,None,None]**2+k[None,:,None]**2+kr[None,None,:]**2
fields={R:fft.irfftn(D*np.exp(-.5*R*R*k2),s=(128,)*3,workers=2) for R in [8,16,24]}
rows=[]
for proxy,r in [('redshift_CMB',rc),('distance_modulus',rd)]:
 for lo,hi in [(20,150),(150,250)]:
  m=(r>=lo)&(r<hi);r0=r[m];n=dirs[m];c=np.asarray(cell)[m];groups=[np.where(c==i)[0] for i in np.unique(c)];rng=np.random.default_rng(20261209)
  def stat(r1):
   xyz=n*r1[:,None]/dx; vals=[]
   for R,f in fields.items():
    for label,idx in [('historical',xyz[:,::-1]+63.5),('alternative',xyz+64)]:
     val=ndi.map_coordinates(f,idx.T,order=1,mode='constant',cval=np.nan,prefilter=False);vals.append(np.mean(val,dtype=np.float64))
   return np.asarray(vals)
  obs=stat(r0); sim=[]
  for j in range(128):
   rp=r0.copy()
   for g in groups: rp[g]=rng.permutation(r0[g])
   sim.append(stat(rp))
  sim=np.asarray(sim)
  for j,(R,label) in enumerate((R,l) for R in fields for l in ['historical','alternative']):
   rows.append(dict(proxy=proxy,lo=lo,hi=hi,n=len(r0),R=R,convention=label,mean_observed=obs[j],mean_shuffled=sim[:,j].mean(),excess=obs[j]-sim[:,j].mean(),shuffle_sd=sim[:,j].std(ddof=1),n_cells=len(groups)))
r=pd.DataFrame(rows);r.to_csv(out/'catalog_control.csv',index=False);print(r.to_string(index=False))
