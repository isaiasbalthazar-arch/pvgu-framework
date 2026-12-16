import numpy as np,pandas as pd,hashlib,zipfile,io,json,sys
from scipy.ndimage import map_coordinates
from pathlib import Path
out=Path(__file__).parent
root=Path(sys.argv[1]); orig=Path(sys.argv[2]); dx=1000/128
z=zipfile.ZipFile(root/'PVGU_CPC03_Saneamento01.zip'); assert z.testzip() is None
man=pd.read_csv(io.BytesIO(z.read('manifest.csv')))
assert all(hashlib.sha256(z.read(r.file)).hexdigest()==r.sha256 for r in man.itertuples())
A=np.loadtxt(io.BytesIO(z.read('rotation.csv')),delimiter=','); assert np.max(abs(A@A.T-np.eye(3)))<1e-12
files=[('CF4_new_128-z008_delta(1).fits.bin','090da12e30a27cc8c37012898f4c5b41', (128,)*3),('CF4_new_128-z008_velocity.fits.bin','15a0b84431c9e85635bd36101b3aa624',(3,128,128,128))]
arr=[]; audits=[]
for fn,md5,shape in files:
 p=root/fn; b=p.read_bytes(); digest=hashlib.md5(b).hexdigest(); assert digest==md5
 header=[b[i:i+80].decode('ascii').rstrip() for i in range(0,2880,80) if b[i:i+80].strip()]; (out/(fn+'.header.txt')).write_text('\n'.join(header)+'\n')
 f=np.frombuffer(b,dtype='>f4',offset=2880,count=np.prod(shape)).reshape(shape).astype('float32'); assert np.isfinite(f).all();arr.append(f)
 audits.append(dict(file=fn,bytes=len(b),md5=digest,sha256=hashlib.sha256(b).hexdigest(),min=float(f.min()),max=float(f.max()),mean=float(f.mean())))
d,v=arr
pd.DataFrame(audits).to_csv(out/'input_audit.csv',index=False)
t=pd.read_csv(out/'anchors.csv'); p=t[['sgx','sgy','sgz']].to_numpy(); rr=np.deg2rad(t[['ra','dec']].to_numpy()); eq=np.array([np.cos(rr[:,1])*np.cos(rr[:,0]),np.cos(rr[:,1])*np.sin(rr[:,0]),np.sin(rr[:,1])]).T; sg=eq@A.T
ang=np.rad2deg(np.arccos(np.clip(np.sum(sg*p/np.linalg.norm(p,axis=1)[:,None],axis=1),-1,1)))
t['angle_deg']=ang;t['max_round_node']=abs(p-np.round(p/dx)*dx).max(axis=1);t['max_round_half']=abs(p-(np.round(p/dx-.5)+.5)*dx).max(axis=1);t.to_csv(out/'anchor_geometry.csv',index=False)
# physical vector norm invariant to component order. Interpolate components before norm.
off=np.array(np.meshgrid(*[np.arange(-30,31,5)]*3,indexing='ij')).reshape(3,-1).T; r=np.linalg.norm(off,axis=1);off=off[(r>=15)&(r<=30)]
def interp(f,p,offset,swap):
 q=p if swap else p[:,::-1]; return map_coordinates(f,(q/dx+offset).T,order=1,mode='constant',cval=np.nan,prefilter=False)
def speed(p,offset,swap): return np.sqrt(sum(interp(f,p,offset,swap)**2 for f in v))
rows=[]
for offset in [64.,63.5]:
 for swap in [False,True]:
  s=speed(p,offset,swap); den=interp(d,p,offset,swap)
  for i,x in enumerate(p):
   sh=speed(x+off,offset,swap); ds=interp(d,x+off,offset,swap)
   rows.append(dict(name=t.name[i],type=t.type[i],offset=offset,swap=swap,delta=den[i],speed=s[i],speed_shell_median=np.median(sh),speed_percentile=np.mean(sh<=s[i]),delta_shell_median=np.median(ds)))
r=pd.DataFrame(rows);r.to_csv(out/'anchor_tests.csv',index=False)
summary=r.groupby(['offset','swap']).agg(n=('speed','size'),median_speed=('speed','median'),median_speed_percentile=('speed_percentile','median'),n_below_shell=('speed_percentile',lambda x:(x<.5).sum())).reset_index();summary.to_csv(out/'summary.csv',index=False)
# divergence interior sphere r <=200, central differences using both component hypotheses
q=np.arange(1,127)-64; rad=np.sqrt(q[:,None,None]**2+q[None,:,None]**2+q[None,None,:]**2)*dx; m=rad<=200
rows=[]
for names,axes in [('XYZ',[2,1,0]),('ZYX',[0,1,2])]:
 div=sum(np.gradient(f,dx,axis=ax)[1:-1,1:-1,1:-1] for f,ax in zip(v,axes)); a=d[1:-1,1:-1,1:-1][m]; b=div[m];rows.append(dict(component_order=names,n=len(a),pearson=np.corrcoef(a,b)[0,1],slope=np.dot(a,b)/np.dot(a,a)))
pd.DataFrame(rows).to_csv(out/'divergence.csv',index=False)
print(t.to_string(index=False));print(summary.to_string(index=False));print(pd.DataFrame(rows));print('manifest CPC03:',len(man));print('CF4 MD5 OK')
