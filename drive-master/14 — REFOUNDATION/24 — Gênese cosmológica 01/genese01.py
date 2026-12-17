import numpy as np, csv, pathlib, time
from scipy import fft, ndimage
from scipy.integrate import solve_ivp, quad
from numba import njit
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
OUT=pathlib.Path(__file__).parent
N=64; L=200.; DX=L/N; OM=.315; H=.674; NS=.965; S8=.811; SEED=20261208
A0=.02; AZ=np.array([.02,.1,.25,.5,1.]); R=8.
def E(a): return np.sqrt(OM/a**3+1-OM)
def growth_rhs(l,y):
    a=np.exp(l); om=OM/a**3/E(a)**2
    return [y[1],1.5*om*y[0]-(2-1.5*om)*y[1]]
sol=solve_ivp(growth_rhs,[np.log(.001),0],[.001,.001],rtol=1e-10,atol=1e-12,dense_output=True)
def growth(a): return sol.sol(np.log(a))/sol.y[0,-1]
K=np.array([2*np.pi*fft.fftfreq(N,DX),2*np.pi*fft.fftfreq(N,DX)])
kx=K[0][:,None,None]; ky=K[1][None,:,None]; kz=2*np.pi*fft.rfftfreq(N,DX)[None,None,:]
ks=[kx,ky,kz]; k2=kx*kx+ky*ky+kz*kz; k=np.sqrt(k2); safe=np.where(k2==0,1,k2)
q=k/(OM*H)*(2.7255/2.7)**2; ell=np.log(2*np.e+1.8*q); T=ell/(ell+(14.2+731/(1+62.5*q))*q*q)
shape=k**NS*T*T; shape[k>=np.pi/DX]=0; shape[0,0,0]=0
rng=np.random.default_rng(SEED)
D=fft.rfftn(rng.normal(size=(N,)*3).astype('f4'))*np.sqrt(shape).astype('f4')
x=8*k; w=np.ones_like(x); m=x!=0; w[m]=3*(np.sin(x[m])-x[m]*np.cos(x[m]))/x[m]**3
D*=S8/fft.irfftn(D*w,s=(N,)*3).std()
disp=np.stack([fft.irfftn(1j*ki/safe*D,s=(N,)*3).ravel() for ki in ks],axis=1)
grid=(np.indices((N,)*3).reshape(3,-1).T*DX).astype(np.float64)
g0,gp0=growth(A0)
pos0=(grid+g0*disp)%L; mom0=A0*A0*E(A0)*gp0*disp
@njit
def cic(pos):
    den=np.zeros((N,N,N),np.float32)
    for p in range(len(pos)):
        x,y,z=pos[p]/DX
        i,j,k=int(x),int(y),int(z)
        u,v,w=x-i,y-j,z-k
        for a in range(2):
            for b in range(2):
                for c in range(2):
                    den[(i+a)%N,(j+b)%N,(k+c)%N]+= (u if a else 1-u)*(v if b else 1-v)*(w if c else 1-w)
    return den
@njit
def interp(pos,force):
    f=np.zeros_like(pos)
    for p in range(len(pos)):
        x,y,z=pos[p]/DX
        i,j,k=int(x),int(y),int(z)
        u,v,w=x-i,y-j,z-k
        for a in range(2):
            for b in range(2):
                for c in range(2):
                    weight=(u if a else 1-u)*(v if b else 1-v)*(w if c else 1-w)
                    for d in range(3):
                        f[p,d]+=weight*force[d,(i+a)%N,(j+b)%N,(k+c)%N]
    return f
def field(pos):
    den=cic(pos); F=fft.rfftn(den-1)
    F[N//2,:,:]=0; F[:,N//2,:]=0; F[:,:,N//2]=0; F[0,0,0]=0
    force=np.stack([fft.irfftn((1j*ki/safe).astype('c8')*F,s=(N,)*3) for ki in ks])
    return interp(pos,force)
def sim(nstep):
    pos=pos0.copy(); mom=mom0.copy(); f=field(pos); out=[cic(pos)]
    for a,b in zip(AZ[:-1],AZ[1:]):
        n=int(np.ceil(nstep*np.log(b/a)/np.log(1/A0)))
        times=np.geomspace(a,b,n+1)
        for aa,bb in zip(times[:-1],times[1:]):
            mid=np.sqrt(aa*bb)
            ka=quad(lambda t:1.5*OM/(t*t*E(t)),aa,mid)[0]
            kb=quad(lambda t:1.5*OM/(t*t*E(t)),mid,bb)[0]
            drift=quad(lambda t:1/(t**3*E(t)),aa,bb)[0]
            mom+=ka*f; pos=(pos+drift*mom)%L; f=field(pos); mom+=kb*f
        out.append(cic(pos))
    return out
def stats(den,a,case,R):
    d=den-1; F=fft.rfftn(d); F[N//2,:,:]=0; F[:,N//2,:]=0; F[:,:,N//2]=0; F[0,0,0]=0
    F*=np.exp(-.5*R**2*k2)
    ds=fft.irfftn(F,s=d.shape); mat=np.empty(d.shape+(3,3),np.float32)
    for i in range(3):
        for j in range(i,3):
            mat[...,i,j]=mat[...,j,i]=fft.irfftn((ks[i]*ks[j]/safe).astype('f4')*F,s=d.shape)
    eig=np.linalg.eigvalsh(mat); Q=.5*((eig[...,0]-eig[...,1])**2+(eig[...,1]-eig[...,2])**2+(eig[...,2]-eig[...,0])**2)
    cls=(eig>.2).sum(axis=-1)
    mask=(ds>=.4)&(ds<.6)
    p10,p90=np.percentile(Q[mask],[10,90]) if mask.sum() else (np.nan,np.nan)
    return dict(case=case,a=a,z=1/a-1,R=R,mass_error=float(abs(den.mean(dtype='f8')-1)),sigma=float(ds.std()),meanQ=float(Q.mean()),Q_var_relerr=float(abs(Q.mean()-ds.var())/max(ds.var(),1e-30)),p10_delta=float(np.percentile(ds,10)),p90_delta=float(np.percentile(ds,90)),n_cond=int(mask.sum()),Q_cond_ratio=float(p90/p10),**{f'vol_{i}':float((cls==i).mean()) for i in range(4)}),ds,Q
def main():
    t=time.time()
    pm=sim(48); print('pm elapsed',time.time()-t,flush=True)
    free=[cic((pos0+mom0*quad(lambda t:1/(t**3*E(t)),A0,a)[0])%L) for a in AZ]
    za=[cic((grid+growth(a)[0]*disp)%L) for a in AZ]
    rows=[]; snapshots={}
    for case,series in [('PM',pm),('no_self_gravity',free),('ZA',za)]:
        for a,den in zip(AZ,series):
            for r in [4.,8.]:
                row,ds,Q=stats(den,a,case,r); rows.append(row)
                if r==4.:snapshots[case,a]=ds
    with (OUT/'metrics.csv').open('w') as f:
        wr=csv.DictWriter(f,fieldnames=rows[0].keys());wr.writeheader();wr.writerows(rows)
    fig,axs=plt.subplots(2,5,figsize=(15,6),layout='constrained')
    for j,a in enumerate(AZ):
        for i,case in enumerate(['PM','no_self_gravity']):
            d=snapshots[case,a][:,:,N//2]
            im=axs[i,j].imshow(np.log10(np.maximum(1+d,1e-3)).T,origin='lower',extent=[0,L,0,L],vmin=-1,vmax=1,cmap='magma')
            axs[i,j].set_title(f'{case}, z={1/a-1:g}');axs[i,j].set_xticks([]);axs[i,j].set_yticks([])
    fig.colorbar(im,ax=axs,label='log10(1+delta), R=4 Mpc/h')
    fig.savefig(OUT/'evolution.png',dpi=150);plt.close(fig)
    np.savez_compressed(OUT/'snapshots.npz',a=AZ,pm=np.stack(pm),free=np.stack(free),za=np.stack(za))
    print('elapsed',time.time()-t)
    for row in rows:
        if row['R']==8: print(row)
if __name__=='__main__':main()
