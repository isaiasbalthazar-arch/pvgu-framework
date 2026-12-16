from pathlib import Path
import sys,zipfile,io
import numpy as np,pandas as pd
from scipy import fft,ndimage as ndi
out=Path(__file__).parent; root=Path(sys.argv[1]);dx=1000/128
z=zipfile.ZipFile(root/'PVGU_CPC03_Saneamento01.zip'); A=np.loadtxt(io.BytesIO(z.read('rotation.csv')),delimiter=','); old=pd.read_csv(io.BytesIO(z.read('landmarks.csv')))
f=np.fromfile(root/'CF4_new_128-z008_delta(1).fits.bin',dtype='>f4',offset=2880,count=128**3).reshape((128,)*3).astype('float32')
D=fft.rfftn(f,workers=2);D[0,0,0]=0;D[64,:,:]=0;D[:,64,:]=0;D[:,:,-1]=0
k=2*np.pi*fft.fftfreq(128,d=dx).astype('float32');kr=2*np.pi*fft.rfftfreq(128,d=dx).astype('float32');k2=k[:,None,None]**2+k[None,:,None]**2+kr[None,None,:]**2
q=np.array(np.meshgrid(*[np.arange(-40,41,4)]*3,indexing='ij')).reshape(3,-1).T;rr=np.linalg.norm(q,axis=1);shell=q[(rr>=20)&(rr<=40)]
rows=[]
for R in [8,16,24]:
 f=fft.irfftn(D*np.exp(-.5*R*R*k2),s=(128,)*3,workers=2)
 for offset in [63.5,64.]:
  for swap in [False,True]:
   def sample(x):
    y=x@A.T; y=y if swap else y[:,::-1]; return ndi.map_coordinates(f,(y/dx+offset).T,order=1,mode='constant',cval=np.nan,prefilter=False)
   for r in old[(old.R==R)&(old['map']=='BORG')].itertuples():
    x=np.array([r.x,r.y,r.z]);c=float(sample(x[None,:])[0]);sh=float(np.nanmedian(sample(x+shell)));oldcf=old[(old.name==r.name)&(old.R==R)&(old['map']=='CF4')].iloc[0]
    rows.append(dict(R=R,name=r.name,offset=offset,swap=swap,BORG_archived=r.center,BORG_contrast_archived=r.center_minus_shell,CF4_archived=oldcf.center,CF4_center=c,CF4_shell=sh,CF4_contrast=c-sh))
r=pd.DataFrame(rows);r.to_csv(out/'landmarks_recheck.csv',index=False)
print(r[(r.R==16)&(r.offset==64)&r.swap].to_string(index=False)); print(r.groupby(['R','offset','swap']).agg(positive=('CF4_center',lambda x:(x>0).sum()),positive_contrast=('CF4_contrast',lambda x:(x>0).sum())).to_string()); print('old reproduction max',abs(r[(r.offset==63.5)&~r.swap].CF4_center-r[(r.offset==63.5)&~r.swap].CF4_archived).max())
