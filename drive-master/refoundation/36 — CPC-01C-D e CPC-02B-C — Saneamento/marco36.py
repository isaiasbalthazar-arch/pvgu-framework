import numpy as np,pandas as pd,pathlib,time,hashlib,csv,sys,gc
from scipy import fft
from scipy.integrate import quad
import cpc0102 as c
import genese01 as g
import particle_test as p
import genese02 as m
O=pathlib.Path(__file__).parent
R0=O.parent/'PVGU_CPC01_02'
for row in csv.DictReader((R0/'manifest.csv').open()):
 assert hashlib.sha256((R0/row['file']).read_bytes()).hexdigest()==row['sha256'],row['file']
print('Marco35 manifest OK',flush=True)
def clean(Z,N):
 Z[N//2,:,:]=0;Z[:,N//2,:]=0;Z[:,:,N//2]=0;Z[0,0,0]=0;return Z
def white(N,seed):
 return clean(fft.rfftn(np.random.default_rng(seed).standard_normal((N,)*3,dtype=np.float32),workers=2)/np.float32(np.sqrt(N**3)),N)
def restrict(Z,N):
 M=Z.shape[0];j=(np.fft.fftfreq(N)*N).round().astype(int)%M
 return clean(Z[np.ix_(j,j,np.arange(N//2+1))].copy(),N)
def init(Z,L,kcut):
 N=Z.shape[0];k,k2,safe=c.kernel(N,L);km=np.sqrt(k2);power=c.norm*c.shape(km);power[km>=kcut]=0;power[0,0,0]=0
 F=clean((Z*np.sqrt(power/L**3)*N**3).astype('c8'),N)
 return np.stack([fft.irfftn((1j*ki/safe).astype('c8')*F,s=(N,)*3,workers=2).ravel() for ki in k],axis=1)
def evolution(N,L,disp,steps):
 grid=np.indices((N,)*3,dtype=np.float64).reshape(3,-1).T*(L/N);pos=(grid+g.g0*disp)%L;mom=g.A0**2*g.E(g.A0)*g.gp0*disp.astype('f8');del grid,disp
 k,k2,safe=c.kernel(N,L);coeff=[(1j*ki/safe).astype('c8') for ki in k];del k,k2,safe
 def force(x):
  F=p.transform(p.cic(x,N,L),N);f=np.stack([fft.irfftn(a*F,s=(N,)*3,workers=2) for a in coeff]);return c.interp(x,f,N,L)
 start=pos.copy();f=force(pos);nactual=0
 for a,b in zip(g.AZ[:-1],g.AZ[1:]):
  ts=np.geomspace(a,b,int(np.ceil(steps*np.log(b/a)/np.log(1/g.A0)))+1)
  for aa,bb in zip(ts[:-1],ts[1:]):
   mid=np.sqrt(aa*bb);ka=quad(lambda t:1.5*g.OM/(t*t*g.E(t)),aa,mid)[0];kb=quad(lambda t:1.5*g.OM/(t*t*g.E(t)),mid,bb)[0];dr=quad(lambda t:1/(t**3*g.E(t)),aa,bb)[0];mom+=ka*f;pos=(pos+dr*mom)%L;f=force(pos);mom+=kb*f;nactual+=1
 return start,pos,nactual
def diag(pos0,pos1,N,L):
 ids=np.arange(len(pos0)) if len(pos0)<=262144 else np.sort(np.random.default_rng(361).choice(len(pos0),262144,replace=False));p0=pos0[ids];p1=pos1[ids]
 d0=p.cic(pos0,N,L);d1=p.cic(pos1,N,L);k,k2,safe=c.kernel(N,L)
 old=(g.N,g.L,g.DX,g.ks,g.k2,g.safe);g.N=N;g.L=L;g.DX=L/N;g.ks=k;g.k2=k2;g.safe=safe;out=[]
 try:
  for R in [8.,16.]:
   a,S=m.fields(d0,R);b,T=m.fields(d1,R);sa=np.array([m.sample(x,p0) for x in S]);sb=np.array([m.sample(x,p1) for x in T]);la=m.sample(a,p0);lb=m.sample(b,p1);lab=np.digitize(la,np.quantile(la,[.25,.5,.75]));se=m.corr(S.reshape(6,-1),T.reshape(6,-1));de=m.scalar(a.ravel(),b.ravel());sig=float(b.std());meanQ=float(1.5*m.dot(T,T).mean());row=dict(R=R,M_L=m.corr(sa,sb),sigma=sig,meanQ=meanQ,M_E=se,delta_E=de,identity_error=abs(se-de),parseval_rel=abs(meanQ-sig**2)/sig**2,mass_error=max(abs(float(x.mean(dtype='f8'))-1) for x in [d0,d1]),initial_corr=m.corr(sa,sa),n_ids=len(ids),delta_L_pearson=np.corrcoef(la,lb)[0,1]);row.update({f'q{i+1}':m.corr(sa[:,lab==i],sb[:,lab==i]) for i in range(4)});out.append(row);del a,b,S,T,sa,sb,la,lb
 finally:g.N,g.L,g.DX,g.ks,g.k2,g.safe=old
 return out
def run(case,Z,L,kcut,steps,diagN,seed):
 t=time.time();N=Z.shape[0];pos0,pos1,nactual=evolution(N,L,init(Z,L,kcut),steps);rows=diag(pos0,pos1,diagN,L)
 for row in rows:row.update(case=case,seed=seed,L=L,N=N,diag_N=diagN,steps=steps,actual_steps=nactual,kcut=kcut)
 df=pd.DataFrame(rows);df.to_csv(O/'results.csv',mode='a',header=not (O/'results.csv').exists(),index=False);print(case,seed,'seconds',round(time.time()-t,1),df[['R','M_L','sigma']].to_dict('records'),flush=True);del pos0,pos1;gc.collect()
def coupled(N,seed,small):
 large=white(N,seed+100000);n=small.shape[0];ratio=N//n;assert ratio*n==N
 f=(np.fft.fftfreq(n)*n).round().astype(int);f=f[f!=-n//2];j=f*ratio%N;iz=np.arange(n//2);large[np.ix_(j,j,iz*ratio)]=small[np.ix_(f%n,f%n,iz)];clean(large,N);assert np.array_equal(large[np.ix_(j,j,iz*ratio)],small[np.ix_(f%n,f%n,iz)]);return large
if __name__=='__main__':
 z=white(128,20261230);lo=restrict(z,96)
 for case,Z,cut,steps in [('spatial96',lo,np.pi*96/200,48),('spatial128_low',z,np.pi*96/200,48),('spatial128_full',z,np.pi*128/200,48),('temporal128',z,np.pi*128/200,96)]:run(case,Z,200.,cut,steps,64,20261230)
 del z,lo;gc.collect()
 for seed in [20261230,20261231]:
  sm=white(64,seed);run('volume200',sm,200.,c.cut,48,64,seed);lg=coupled(128,seed,sm);run('volume400',lg,400.,c.cut,48,128,seed);del lg,sm;gc.collect()
