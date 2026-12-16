"""Gênese 02: same periodic PM simulation as Gênese 01, with trajectory IDs.
Synthetic cosmological model, not an observational test. No new gravitational law.
"""
import numpy as np, csv, pathlib, sys, time
from scipy import fft, ndimage
from scipy.integrate import quad
import genese01 as g
OUT=pathlib.Path(__file__).parent
def trajectories(nstep, pos0, mom0):
    pos=pos0.copy(); mom=mom0.copy(); f=g.field(pos)
    out=[pos.copy()]
    for a,b in zip(g.AZ[:-1],g.AZ[1:]):
        n=int(np.ceil(nstep*np.log(b/a)/np.log(1/g.A0)))
        times=np.geomspace(a,b,n+1)
        for aa,bb in zip(times[:-1],times[1:]):
            mid=np.sqrt(aa*bb)
            ka=quad(lambda t:1.5*g.OM/(t*t*g.E(t)),aa,mid)[0]
            kb=quad(lambda t:1.5*g.OM/(t*t*g.E(t)),mid,bb)[0]
            drift=quad(lambda t:1/(t**3*g.E(t)),aa,bb)[0]
            mom+=ka*f; pos=(pos+drift*mom)%g.L; f=g.field(pos); mom+=kb*f
        out.append(pos.copy())
    return out
# six components in orthonormal basis of symmetric matrices (off-diagonals sqrt(2))
def fields(den,R):
    F=fft.rfftn(den-1)
    F[g.N//2,:,:]=0; F[:,g.N//2,:]=0; F[:,:,g.N//2]=0; F[0,0,0]=0
    F*=np.exp(-.5*R*R*g.k2)
    d=fft.irfftn(F,s=den.shape)
    s=[]
    for i,j in [(0,0),(1,1),(2,2),(0,1),(0,2),(1,2)]:
        x=(g.ks[i]*g.ks[j]/g.safe-(1/3 if i==j else 0))
        s.append(fft.irfftn(F*x.astype('f4'),s=den.shape)*(1 if i==j else np.sqrt(2)))
    return d,np.array(s)
def sample(a,pos):
    return ndimage.map_coordinates(a,pos.T/g.DX,order=1,mode='grid-wrap',prefilter=False)
def dot(a,b):
    return np.sum(a*b,axis=0,dtype=np.float64)
def corr(a,b):
    return float(np.mean(dot(a,b))/np.sqrt(np.mean(dot(a,a))*np.mean(dot(b,b))))
def scalar(a,b):
    return corr(a[None,:],b[None,:])
def diagnostics(case,seed,positions,original=None):
    rows=[]; check=[]; cond=[]
    dens=[g.cic(p) for p in positions]
    if original is not None:
        for a,d,ref in zip(g.AZ,dens,original):
            check.append(dict(case=case,a=a,max_density_diff=float(np.max(abs(d-ref))),rms_density_diff=float(np.sqrt(np.mean((d-ref)**2)))))
    for R in [8.,16.]:
        d0,S0=fields(dens[0],R)
        s0=np.array([sample(x,positions[0]) for x in S0])
        l0=sample(d0,positions[0])
        norm0=np.sqrt(dot(s0,s0)); perm=np.random.default_rng(201).permutation(len(norm0))
        edges=np.quantile(l0,[0,.25,.5,.75,1])
        for a,p,den in zip(g.AZ,positions,dens):
            d,S=fields(den,R)
            s=np.array([sample(x,p) for x in S]); l=sample(d,p)
            norm=np.sqrt(dot(s,s)); valid=(norm*norm0>1e-20)
            align=dot(s,s0)[valid]/(norm*norm0)[valid]
            M_E=corr(S.reshape(6,-1),S0.reshape(6,-1)); d_E=scalar(d.ravel(),d0.ravel())
            M_L=corr(s,s0); d_L=scalar(l,l0)
            pearson=float(np.corrcoef(l,l0)[0,1])
            rows.append(dict(case=case,seed=seed,R=R,a=a,z=1/a-1,M_E=M_E,delta_E=d_E,identity_error=abs(M_E-d_E),M_L=M_L,delta_L_uncentered=d_L,delta_L_pearson=pearson,mean_local=float(align.mean()),median_local=float(np.median(align)),p10_local=float(np.quantile(align,.1)),p90_local=float(np.quantile(align,.9)),frac_positive=float((align>0).mean()),shuffle_M_L=corr(s,s0[:,perm]),sigma=float(d.std()),meanQ=float(1.5*dot(S,S).mean()),mass_error=abs(float(den.mean(dtype=np.float64))-1),valid=int(valid.sum())))
            for i in range(4):
                mask=(l0>=edges[i]) & ((l0<edges[i+1]) if i<3 else (l0<=edges[i+1])) & valid
                al=dot(s[:,mask],s0[:,mask])/(norm[mask]*norm0[mask])
                cond.append(dict(case=case,seed=seed,R=R,a=a,z=1/a-1,quartile=i+1,n=int(mask.sum()),initial_delta_lo=edges[i],initial_delta_hi=edges[i+1],M_L=corr(s[:,mask],s0[:,mask]),delta_L_uncentered=scalar(l[mask],l0[mask]),mean_local=float(al.mean())))
    return rows,check,cond
def initial(seed):
    # Same transfer function and single-realization sigma8 normalization as Gênese 01.
    k=g.k; q=k/(g.OM*g.H)*(2.7255/2.7)**2
    ell=np.log(2*np.e+1.8*q); T=ell/(ell+(14.2+731/(1+62.5*q))*q*q)
    shape=k**g.NS*T*T; shape[k>=np.pi/g.DX]=0; shape[0,0,0]=0
    D=fft.rfftn(np.random.default_rng(seed).normal(size=(g.N,)*3).astype('f4'))*np.sqrt(shape).astype('f4')
    x=8*k; w=np.ones_like(x); m=x!=0; w[m]=3*(np.sin(x[m])-x[m]*np.cos(x[m]))/x[m]**3
    D*=g.S8/fft.irfftn(D*w,s=(g.N,)*3).std()
    disp=np.stack([fft.irfftn(1j*ki/g.safe*D,s=(g.N,)*3).ravel() for ki in g.ks],axis=1)
    return disp
def write(name,rows):
    with (OUT/name).open('w') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
def run(cases):
    rows=[]; checks=[]; cond=[]
    orig=np.load(OUT/'snapshots.npz')
    for case,seed,nstep in cases:
        t=time.time()
        disp=g.disp if seed==g.SEED else initial(seed)
        pos0=(g.grid+g.g0*disp)%g.L; mom0=g.A0*g.A0*g.E(g.A0)*g.gp0*disp
        pos=trajectories(nstep,pos0,mom0) if case.startswith('PM') else [(g.grid+g.growth(a)[0]*disp)%g.L for a in g.AZ]
        ref=orig['pm'] if (case=='PM48' and seed==g.SEED) else orig['za'] if (case=='ZA' and seed==g.SEED) else None
        r,c,d=diagnostics(case,seed,pos,ref)
        rows+=r; checks+=c; cond+=d
        if case=='PM48' and seed==g.SEED:
            np.savez_compressed(OUT/'trajectories_PM48.npz',a=g.AZ,positions=np.stack(pos),particle_id=np.arange(len(pos0),dtype=np.int32))
        print(case,seed,'elapsed',round(time.time()-t,2),flush=True)
    return rows,checks,cond
if __name__=='__main__':
    rows,checks,cond=run([('PM48',g.SEED,48),('ZA',g.SEED,0),('PM96',g.SEED,96),('PM48',g.SEED+1,48),('ZA',g.SEED+1,0)])
    write('memory.csv',rows); write('reproduction.csv',checks); write('conditional.csv',cond)
