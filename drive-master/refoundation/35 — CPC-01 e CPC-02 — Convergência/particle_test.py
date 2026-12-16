
"""Matched-phase force mesh refinement, fixed particle load; not full convergence."""
import numpy as np, csv, time
from scipy import fft, ndimage
from scipy.integrate import quad
from numba import njit
import genese01 as g
import genese02 as m
@njit
def cic(pos,N,L):
    den=np.zeros((N,N,N),np.float32)
    for x,y,z in pos*N/L:
        i,j,k=int(x),int(y),int(z)
        u,v,w=x-i,y-j,z-k
        for a in range(2):
            for b in range(2):
                for c in range(2):
                    den[(i+a)%N,(j+b)%N,(k+c)%N]+=(u if a else 1-u)*(v if b else 1-v)*(w if c else 1-w)
    return den*(N**3/len(pos))
def kernel(N):
    k=[2*np.pi*fft.fftfreq(N,g.L/N)[:,None,None],2*np.pi*fft.fftfreq(N,g.L/N)[None,:,None],2*np.pi*fft.rfftfreq(N,g.L/N)[None,None,:]]
    k2=sum(x*x for x in k); safe=np.where(k2==0,1,k2)
    return k,k2,safe
def transform(den,N):
    F=fft.rfftn(den-1)
    F[N//2,:,:]=0; F[:,N//2,:]=0; F[:,:,N//2]=0; F[0,0,0]=0
    return F
def force(pos,N,k,safe):
    F=transform(cic(pos,N,g.L),N)
    f=np.stack([fft.irfftn((1j*ki/safe).astype('c8')*F,s=(N,)*3) for ki in k])
    return np.stack([ndimage.map_coordinates(fi,pos.T*N/g.L,order=1,mode='grid-wrap',prefilter=False) for fi in f],axis=1).astype('f8')
def run(N,seed,nstep=48,P=64):
    k,k2,safe=kernel(N)
    disp=g.disp if seed==g.SEED else m.initial(seed)
    if P!=64:
        from scipy.signal import resample
        d=disp.reshape((64,64,64,3))
        for ax in range(3): d=resample(d,P,axis=ax)
        disp=d.reshape(-1,3)
        grid=np.indices((P,)*3).reshape(3,-1).T*g.L/P
    else: grid=g.grid
    pos=(grid+g.g0*disp)%g.L; mom=g.A0*g.A0*g.E(g.A0)*g.gp0*disp
    f=force(pos,N,k,safe)
    positions=[pos.copy()]
    for a,b in zip(g.AZ[:-1],g.AZ[1:]):
        n=int(np.ceil(nstep*np.log(b/a)/np.log(1/g.A0)))
        times=np.geomspace(a,b,n+1)
        for aa,bb in zip(times[:-1],times[1:]):
            mid=np.sqrt(aa*bb)
            ka=quad(lambda t:1.5*g.OM/(t*t*g.E(t)),aa,mid)[0]
            kb=quad(lambda t:1.5*g.OM/(t*t*g.E(t)),mid,bb)[0]
            drift=quad(lambda t:1/(t**3*g.E(t)),aa,bb)[0]
            mom+=ka*f;pos=(pos+drift*mom)%g.L;f=force(pos,N,k,safe);mom+=kb*f
        positions.append(pos.copy())
    # common diagnostic mesh 64, isolates force-resolution effect
    old=g.cic
    g.cic=lambda p:cic(p,64,g.L).astype('f4')
    try: rows,_,cond=m.diagnostics('mesh'+str(N)+'_P'+str(P),seed,positions)
    finally: g.cic=old
    for r in rows: r['force_N']=N;r['diag_N']=g.N;r['particles']=len(pos)
    for r in cond:r['force_N']=N
    return rows,cond

if __name__=='__main__':
    t=time.time()
    for N,P in [(96,96),(128,128)]:
        r,c=run(N,g.SEED,P=P)
        m.write(f'memory_{N}_P{P}.csv',r);m.write(f'conditional_{N}_P{P}.csv',c)
        print(N,P,round(time.time()-t,2),[(x['R'],x['M_L']) for x in r if x['z']==0],flush=True)
