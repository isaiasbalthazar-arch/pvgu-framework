import sys,time,csv,hashlib,pathlib
import numpy as np
from scipy import fft,ndimage
from scipy.integrate import quad
from scipy.signal import resample
from numba import njit
import genese01 as g
import genese02 as m
import particle_test as p
OUT=pathlib.Path(__file__).parent
@njit
def interp(pos,field,N,L):
    out=np.zeros((len(pos),3),np.float64)
    for t in range(len(pos)):
        x,y,z=pos[t]*N/L;i,j,k=int(x),int(y),int(z);u,v,w=x-i,y-j,z-k
        for a in range(2):
            for b in range(2):
                for c in range(2):
                    weight=(u if a else 1-u)*(v if b else 1-v)*(w if c else 1-w)
                    for d in range(3):out[t,d]+=weight*field[d,(i+a)%N,(j+b)%N,(k+c)%N]
    return out

def kernel(N,L):
    k=[2*np.pi*fft.fftfreq(N,L/N)[:,None,None],2*np.pi*fft.fftfreq(N,L/N)[None,:,None],2*np.pi*fft.rfftfreq(N,L/N)[None,None,:]];k2=sum(x*x for x in k);return k,k2,np.where(k2==0,1,k2)
def evolution(N,L,disp):
    grid=np.indices((N,)*3).reshape(3,-1).T*(L/N);pos=(grid+g.g0*disp)%L;mom=g.A0**2*g.E(g.A0)*g.gp0*disp
    k,k2,safe=kernel(N,L);coeff=[(1j*ki/safe).astype('c8') for ki in k]
    def force(x):
        F=p.transform(p.cic(x,N,L),N);f=np.stack([fft.irfftn(c*F,s=(N,)*3,workers=2) for c in coeff]);return interp(x,f,N,L)
    f=force(pos);positions=[pos.copy()]
    for a,b in zip(g.AZ[:-1],g.AZ[1:]):
        times=np.geomspace(a,b,int(np.ceil(48*np.log(b/a)/np.log(1/g.A0)))+1)
        for aa,bb in zip(times[:-1],times[1:]):
            mid=np.sqrt(aa*bb);ka=quad(lambda t:1.5*g.OM/(t*t*g.E(t)),aa,mid)[0];kb=quad(lambda t:1.5*g.OM/(t*t*g.E(t)),mid,bb)[0];dr=quad(lambda t:1/(t**3*g.E(t)),aa,bb)[0];mom+=ka*f;pos=(pos+dr*mom)%L;f=force(pos);mom+=kb*f
        positions.append(pos.copy())
    return positions

def diag(case,seed,L,N,P,positions,forceN):
    old=(g.N,g.L,g.DX,g.ks,g.k2,g.safe,g.cic);g.N=N;g.L=L;g.DX=L/N;g.ks,g.k2,g.safe=kernel(N,L);g.cic=lambda x:p.cic(x,N,L)
    try: rows,_,cond=m.diagnostics(case,seed,positions)
    finally:g.N,g.L,g.DX,g.ks,g.k2,g.safe,g.cic=old
    for r in rows:
        r.update(L=L,force_N=forceN,P=P,diag_N=N,steps=48,parseval_rel=abs(r['meanQ']-r['sigma']**2)/r['sigma']**2)
        for c in cond:
            if c['R']==r['R'] and c['a']==r['a']:r['q'+str(c['quartile'])]=c['M_L']
    return rows

def shape(k):
    q=k/(g.OM*g.H)*(2.7255/2.7)**2;ell=np.log(2*np.e+1.8*q);T=ell/(ell+(14.2+731/(1+62.5*q))*q*q);return k**g.NS*T*T
def window(x):return 3*(np.sin(x)-x*np.cos(x))/x**3 if x else 1.
cut=np.pi/3.125;norm=g.S8**2/quad(lambda k:k*k*shape(k)*window(8*k)**2/(2*np.pi**2),0,cut,epsabs=1e-12)[0]
def volume_init(N,L,seed):
    k,k2,safe=kernel(N,L);km=np.sqrt(k2);power=norm*shape(km);power[km>=cut]=0;power[0,0,0]=0;D=fft.rfftn(np.random.default_rng(seed).normal(size=(N,)*3).astype('f4'))*np.sqrt(power/(L/N)**3).astype('f4');return np.stack([fft.irfftn((1j*ki/safe).astype('c8')*D,s=(N,)*3).ravel() for ki in k],axis=1)
def write(rows):
    with (OUT/'results.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
if __name__=='__main__':
    root=pathlib.Path(sys.argv[1]);rows=[];start=time.time();print('ensemble normalization',norm,flush=True)
    for sub in ['02','03']:
        base=root/sub;audit=list(csv.DictReader((base/'manifest.csv').open()))
        for r in audit:assert hashlib.sha256((base/r['file']).read_bytes()).hexdigest()==r['sha256'],(sub,r['file'])
        print('manifest',sub,len(audit),'OK',flush=True)
    tr=np.load(root/'02'/'trajectories_PM48.npz');pos=tr['positions'];assert np.array_equal(tr['particle_id'],np.arange(64**3))
    for N in [64,96,128]:
        rows+=diag('diagnostic',g.SEED,200.,N,64,pos,64);write(rows);print('diagnostic',N,round(time.time()-start,1),flush=True)
    for L,N in [(100.,32),(200.,64),(300.,96)]:
        for seed in [20261220,20261221]:
            rngseed=seed+int(L)*100;pos=evolution(N,L,volume_init(N,L,rngseed));rows+=diag('volume',rngseed,L,N,N,pos,N);write(rows);print('volume',L,rngseed,round(time.time()-start,1),flush=True)
    for N in [64,96,128]:
        d=m.initial(g.SEED+1).reshape(64,64,64,3)
        if N!=64:
            for ax in range(3):d=resample(d,N,axis=ax)
        pos=evolution(N,200.,d.reshape(-1,3));rows+=diag('joint_seed2',g.SEED+1,200.,64,N,pos,N);write(rows);print('joint',N,round(time.time()-start,1),flush=True)
