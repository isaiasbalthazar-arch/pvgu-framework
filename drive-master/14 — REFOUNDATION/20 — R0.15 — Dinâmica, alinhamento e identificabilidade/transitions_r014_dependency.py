import numpy as np
from scipy import fft, ndimage
from scipy.special import xlogy
from pathlib import Path
import csv, hashlib, json, sys
base=Path('/mnt/data'); out=base/'transition_audit'
def save(n,rows):
    with (out/n).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def boundary(sign):
    a=np.zeros(sign.shape,bool)
    for axis in range(sign.ndim):
        x=[slice(None)]*sign.ndim;y=x.copy();x[axis]=slice(1,None);y[axis]=slice(None,-1)
        x=tuple(x);y=tuple(y);m=sign[x]!=sign[y];a[x]|=m;a[y]|=m
    return a
def grad(a,dx):
    g=np.zeros(a.shape,np.float32)
    for x in np.gradient(a,dx):g+=x*x
    return np.sqrt(g)
def stats(tag,R,kind,cond,gcond,primary,secondary,sign,mask):
    b=boundary(sign); near=b&mask; far=~ndimage.binary_dilation(b,iterations=1)&mask
    # density bins .1; quartile cuts based on combined near/far
    sel=near|far
    db=np.floor(cond*10).astype(np.int32)
    cut=np.quantile(gcond[sel],[.25,.5,.75])
    gb=np.searchsorted(cut,gcond,side='right')
    # only shared support, weighted near counts
    rows=[]; block=[]
    for name,a in [('primary',primary),('secondary',secondary)]:
        a0=a[near]; a1=a[far]
        med0=float(np.median(a0)); med1=float(np.median(a1))
        w=[]; m0=[];m1=[]
        for d in np.unique(db[near]):
            for g in range(4):
                s=(db==d)&(gb==g)
                n0=near&s;n1=far&s
                c0=int(n0.sum());c1=int(n1.sum())
                if min(c0,c1)<20:continue
                w.append(c0);m0.append(float(np.median(a[n0])));m1.append(float(np.median(a[n1])))
        M0=np.average(m0,weights=w) if w else np.nan; M1=np.average(m1,weights=w) if w else np.nan
        rows.append(dict(dataset=tag,R=R,interface=kind,metric=name,n_near=len(a0),n_far=len(a1),median_near=med0,median_far=med1,raw_ratio=med0/med1 if med1 else np.nan,matched_strata=len(w),matched_near=sum(w),coverage=sum(w)/len(a0) if len(a0) else np.nan,weighted_stratum_median_near=M0,weighted_stratum_median_far=M1,matched_ratio=M0/M1 if M1 else np.nan))
        for idx in np.ndindex(*(2,)*cond.ndim):
            sl=tuple(slice(i*n//2,(i+1)*n//2) for i,n in zip(idx,cond.shape))
            av=a[sl];n=near[sl];f=far[sl]; nn=int(n.sum());nf=int(f.sum())
            if min(nn,nf)>=20:
                md0=float(np.median(av[n]));md1=float(np.median(av[f]))
                block.append(dict(dataset=tag,R=R,interface=kind,metric=name,block=''.join(map(str,idx)),n_near=nn,n_far=nf,raw_ratio=md0/md1 if md1 else np.nan))
    return rows,block
def spectral(a,dx,scales,step=1):
    N=a.shape[0]; assert a.shape==(N,)*3
    k=2*np.pi*fft.fftfreq(N,d=dx).astype(np.float32)
    kz=k[:,None,None];ky=k[None,:,None];kx=2*np.pi*fft.rfftfreq(N,d=dx).astype(np.float32)[None,None,:]
    k2=kz*kz+ky*ky+kx*kx
    inv=np.zeros_like(k2);np.divide(1,k2,out=inv,where=k2>0)
    D=fft.rfftn(a.astype(np.float32),workers=2);D[0,0,0]=0;D[N//2,:,:]=0;D[:,N//2,:]=0;D[:,:,-1]=0
    for R in scales:
        ds=D*np.exp(-.5*R*R*k2)
        smooth=fft.irfftn(ds,s=a.shape,workers=2)
        s=smooth[::step,::step,::step].copy()
        q=np.zeros_like(s)
        for i,u in enumerate([kz,ky,kx]):
            for j,v in enumerate([kz,ky,kx]):
                if j<i:continue
                val=fft.irfftn(ds*(u*v*inv),s=a.shape,workers=2)[::step,::step,::step].copy()
                if i==j:val-=s/3
                q+=(1.5 if i==j else 3)*val*val
        yield R,s,q
def border_mask(shape,m):
    mask=np.zeros(shape,bool);mask[tuple(slice(m,-m) for _ in shape)]=True
    return mask
def borg():
    d=np.load(out/'borg_sdss_density.npz',allow_pickle=False);t=np.load(out/'borg_sdss_tweb.npz',allow_pickle=False)
    assert np.array_equal(d['ranges'],t['ranges'])
    a=d['mean'].astype(np.float32);dx=750/256;step=2
    kl=np.zeros((128,)*3,np.float32);pv=None
    for n,pr in zip(['voids','sheets','filaments','clusters'],[.14261,.59561,.24980,.01198]):
        v=t[n][::step,::step,::step].astype(np.float32)
        kl+=xlogy(v,v/pr)/np.log(2)
        if n=='voids':pv=v.copy()
    results=[];blocks=[]
    for R,s,q in spectral(a,dx,[8,16],step):
        mask=border_mask(s.shape,int(np.ceil(3*R/(step*dx))))&(kl>=.5)
        gd=grad(s,dx*step);gq=grad(q,dx*step)
        for kind,sign in [('Pvoid>=.5',pv>=.5),('delta=0',s>=0)]:
            r,b=stats('BORG',R,kind,s,gd,gq,q,sign,mask);results+=r;blocks+=b
        print('BORG',R,mask.sum(),flush=True)
    save('borg03_transitions.csv',results);save('borg03_blocks.csv',blocks)
def read_primary(p):
    with p.open('rb') as f:
        h={};n=0;done=False
        while not done:
            b=f.read(2880);n+=len(b)
            if len(b)!=2880:raise ValueError('FITS header')
            for i in range(0,2880,80):
                c=b[i:i+80].decode('ascii');k=c[:8].strip()
                if k=='END':done=True;break
                if c[8:10]=='= ':h[k]=c[10:].split('/')[0].strip().strip("'").strip()
    assert h['BITPIX']=='-32' and float(h.get('BSCALE',1))==1 and float(h.get('BZERO',0))==0
    shape=tuple(int(h['NAXIS'+str(i)]) for i in range(int(h['NAXIS']),0,-1))
    assert p.stat().st_size>=n+np.prod(shape)*4
    return np.memmap(p,dtype='>f4',offset=n,shape=shape,mode='r')
def cf4():
    a=read_primary(base/'CF4_new_128-z008_delta(1).fits');v=read_primary(base/'CF4_new_128-z008_velocity.fits');assert v.shape==(3,)+a.shape
    N=128;dx=1000/N;k=2*np.pi*fft.fftfreq(N,d=dx).astype(np.float32);K=[k[:,None,None],k[None,:,None],2*np.pi*fft.rfftfreq(N,d=dx).astype(np.float32)[None,None,:]]
    k2=sum(x*x for x in K);div=0
    for i in range(3):
        vfft=fft.rfftn(v[i].astype(np.float32),workers=2);vfft[N//2,:,:]=0;vfft[:,N//2,:]=0;vfft[:,:,-1]=0
        div=div+1j*K[i]*vfft
    u=(np.arange(N)+.5-N/2)*dx; rad2=u[:,None,None]**2+u[None,:,None]**2+u[None,None,:]**2
    results=[];blocks=[];signs=[]
    for R,s,q in spectral(a,dx,[8,16]):
        theta=fft.irfftn(div*np.exp(-.5*R*R*k2),s=a.shape,workers=2)
        mask=border_mask(s.shape,int(np.ceil(3*R/dx)))&(rad2<=300**2)
        gd=grad(s,dx);gq=grad(q,dx)
        for kind,sign in [('delta=0',s>=0),('div=0',theta>=0)]:
            r,b=stats('CF4',R,kind,s,gd,gq,q,sign,mask);results+=r;blocks+=b
        d0=boundary(s>=0)&mask;d1=boundary(theta>=0)&mask
        signs.append(dict(R=R,n=int(mask.sum()),pearson=np.corrcoef(s[mask],theta[mask])[0,1],sign_agreement=np.mean((s[mask]>=0)==(theta[mask]<=0)),n_density_boundary=int(d0.sum()),n_velocity_boundary=int(d1.sum()),intersection=int((d0&d1).sum()),jaccard=(d0&d1).sum()/(d0|d1).sum()))
        print('CF4',R,signs[-1],flush=True)
    save('cf4_02_transitions.csv',results);save('cf4_02_blocks.csv',blocks);save('cf4_02_signs.csv',signs)
def hff():
    from scipy.integrate import quad
    p='hlsp_frontier_model_abell2744_glafic_v4_'
    arr=[read_primary(base/(p+n+'.fits')) for n in ['kappa','gamma1','gamma2']]
    chi=lambda z:quad(lambda x:1/np.sqrt(.3*(1+x)**3+.7),0,z)[0]
    beta=1-chi(.308)/chi(2)
    def reduce(a,m):
        ny,nx=a.shape;ny=ny//m*m;nx=nx//m*m
        return np.vstack([np.asarray(a[j:j+m,:nx],dtype=np.float64).reshape(m,nx//m,m).mean(axis=(0,2)) for j in range(0,ny,m)]).astype(np.float32)
    results=[];blocks=[]
    for m in [10,20,40]:
        k,g1,g2=[reduce(a,m) for a in arr];g=np.hypot(g1,g2);det=(1-beta*k)**2-beta**2*g*g
        dx=.03*m;mask=border_mask(k.shape,2)
        r,b=stats('HFF',dx,'detA=0',k,grad(k,dx),grad(g,dx),g,det>=0,mask);results+=r;blocks+=b
        print('HFF',dx,flush=True)
    save('hff02_transitions.csv',results);save('hff02_blocks.csv',blocks)
if __name__=='__main__':
    for tag,fn in [('borg',borg),('cf4',cf4),('hff',hff)]:
        if len(sys.argv)==1 or tag in sys.argv[1:]:fn()
