"""E18 pilot: descriptive radial profiles on BORG posterior-mean density.
Input path contains original BORG archives. No independent voxel inference.
Selection: root voids, Rv >= 20 Mpc/h, margin 2Rv + 24 Mpc/h,
KL at center >= 0,0.1,0.5 bit. R=8 Mpc/h smoothing.
"""
import argparse,csv,io,shutil,tarfile,tempfile
from pathlib import Path
import numpy as np
import scipy.fft as fft
import scipy.ndimage as ndi

def load(archive,handler):
    with tarfile.open(archive,'r|gz') as t:
        m=t.next()
        with tempfile.TemporaryFile() as f:
            shutil.copyfileobj(t.extractfile(m),f)
            f.seek(0)
            with np.load(f) as d: return handler(d)

def get_kl(z):
    kl=np.zeros((256,256,256),dtype=np.float32)
    for k,prior in zip(['voids','sheets','filaments','clusters'],[.14261,.59561,.24980,.01198]):
        a=z[k].astype(np.float32)
        np.maximum(a,1e-30,out=a)
        kl+=a*np.log2(a/prior)
    return kl,z['ranges']

def run(p,out):
    density,ranges=load(p/'borg_sdss_density.tar.gz',lambda d:(d['mean'],d['ranges']))
    kl,kr=load(p/'borg_sdss_tweb.tar.gz',get_kl)
    assert density.shape==(256,256,256)
    assert np.allclose(ranges,[-700,50,-375,375,-50,700]) and np.array_equal(ranges,kr)
    roots={}
    with tarfile.open(p/'borg_sdss_voids.tar.gz','r|gz') as t:
        for m in t:
            for i in (1,2,3):
                if f'centers_central_constrained_{i}_' in m.name:
                    c=np.loadtxt(io.BytesIO(t.extractfile(m).read()),usecols=(0,1,2,4,7,10,11))
                    roots[i]=c[(c[:,5]==-1)&(c[:,6]==0)&(c[:,3]>=20)]
    dx=750/256
    kx=2*np.pi*fft.rfftfreq(256,d=dx)
    ky=2*np.pi*fft.fftfreq(256,d=dx)
    K=[ky[:,None,None],ky[None,:,None],kx[None,None,:]]
    ksq=(K[0]**2+K[1]**2+K[2]**2).astype(np.float32)
    D=fft.rfftn(density,workers=2)
    D[0,0,0]=0
    D[128,:,:]=0;D[:,128,:]=0;D[:,:,128]=0
    D*=np.exp(-.5*8**2*ksq)
    ds=fft.irfftn(D,s=density.shape,workers=2)
    ksq[0,0,0]=1
    Q=np.zeros_like(ds)
    for i in range(3):
        for j in range(i,3):
            fac=(K[i]*K[j]/ksq).astype(np.float32)
            if i==j: fac-=np.float32(1/3)
            a=fft.irfftn(D*fac,s=density.shape,workers=2)
            Q+=np.float32(1.5*(1 if i==j else 2))*a*a
    print("mean Q, var delta",float(Q.mean()),float(ds.var()))
    ii=np.arange(128)
    phi=ii*np.pi*(3-np.sqrt(5));z0=1-2*(ii+.5)/128
    dirs=np.column_stack([np.sqrt(1-z0*z0)*np.cos(phi),np.sqrt(1-z0*z0)*np.sin(phi),z0])
    def sample(f,xyz):
        return ndi.map_coordinates(f,(xyz[...,::-1]/dx-.5).reshape(-1,3).T,order=1,mode='nearest',prefilter=False).reshape(xyz.shape[:-1])
    results=[]
    for i,c in roots.items():
        margin=2*c[:,3]+24
        c=c[np.all((c[:,:3]>margin[:,None])&(c[:,:3]<(750-margin[:,None])),axis=1)]
        kval=sample(kl,c[:,:3])
        for cut in [0,.1,.5]:
            sel=c[kval>=cut]
            if not len(sel): continue
            for x in [0,.5,1,1.5,2]:
                xyz=sel[:,None,:3]+x*sel[:,None,3:4]*dirs[None,:,:]
                dd=sample(ds,xyz).mean(axis=1);qq=sample(Q,xyz).mean(axis=1)
                ksample=sample(kl,xyz)
                results.append([i,cut,len(sel),x,float(np.median(dd)),float(np.median(qq)),float(np.mean(ksample>=cut)),float(np.percentile(dd,10)),float(np.percentile(dd,90)),float(np.percentile(qq,10)),float(np.percentile(qq,90))])
    out.mkdir(parents=True,exist_ok=True)
    with (out/'e18_pilot_profiles.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['catalog','KL_center_min_bit','n_voids','r_over_Rv','median_shell_mean_delta','median_shell_mean_Q','shell_fraction_KL_ge_cut','p10_shell_mean_delta','p90_shell_mean_delta','p10_shell_mean_Q','p90_shell_mean_Q']);w.writerows(sorted(results,key=lambda r:(r[0],r[1],r[3])))
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('input',type=Path);ap.add_argument('output',type=Path)
    a=ap.parse_args();run(a.input,a.output)
