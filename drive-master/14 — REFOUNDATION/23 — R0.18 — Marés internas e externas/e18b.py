"""E18B: periodic tidal tensor source split at nearest voxel centers.
Split the Gaussian-smoothed, zero-mean density; not a causal attribution.
Same BORG catalog selection as E18; no independent-void significance.
"""
import argparse,csv,hashlib,io,tarfile
from pathlib import Path
import numpy as np
from scipy import fft,ndimage as ndi
from e18_pilot import load,get_kl
N=256; dx=750/N
expected={
"borg_sdss_density.tar.gz":"b9ccf0a1703c9a33b970538111576279da4cbc8c1104272dae53015c500acdc4",
"borg_sdss_tweb.tar.gz":"0a182385d580107a66224ab56748ee1a564b205f6001c81b6bec181e87f99239",
"borg_sdss_voids.tar.gz":"24eb457dd6efa0de33e02630deafeb7b28a2590b9d45d5ae6db3b5e3d51041a0"}
def sample(f,xyz):
    return ndi.map_coordinates(f,(xyz[...,::-1]/dx-.5).reshape(-1,3).T,order=1,mode="nearest",prefilter=False).reshape(xyz.shape[:-1])
def write(path,rows):
    with open(path,"w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def prepare(p):
    for n,e in expected.items():
        with open(p/n,"rb") as f: assert hashlib.file_digest(f,"sha256").hexdigest()==e,n
    d,r=load(p/"borg_sdss_density.tar.gz",lambda a:(a["mean"],a["ranges"]))
    kl,kr=load(p/"borg_sdss_tweb.tar.gz",get_kl)
    assert np.array_equal(r,kr) and np.allclose(r,[-700,50,-375,375,-50,700])
    roots={}
    with tarfile.open(p/"borg_sdss_voids.tar.gz","r|gz") as t:
        for m in t:
            for i in (1,2,3):
                if f"centers_central_constrained_{i}_" in m.name:
                    c=np.loadtxt(io.BytesIO(t.extractfile(m).read()),usecols=(0,1,2,4,7,10,11))
                    c=c[(c[:,5]==-1)&(c[:,6]==0)&(c[:,3]>=20)]
                    margin=2*c[:,3]+24
                    roots[i]=c[np.all((c[:,:3]>margin[:,None])&(c[:,:3]<750-margin[:,None]),axis=1)]
    return d,kl,roots
def setup(kl,roots):
    c=np.concatenate([roots[i] for i in (1,2,3)])
    cats=np.concatenate([np.full(len(roots[i]),i) for i in (1,2,3)])
    kval=sample(kl,c[:,:3]); keep=kval>=.1
    c,cats,kval=c[keep],cats[keep],kval[keep]
    xyz=c[:,:3]; rv=c[:,3]
    ij=np.rint(xyz[:,::-1]/dx-.5).astype(int)
    radii=rv[:,None]*np.array([.5,1.,2.])
    m=int(np.ceil(radii.max()/dx))
    off=np.stack(np.meshgrid(*[np.arange(-m,m+1)]*3,indexing="ij"),axis=-1).reshape(-1,3)
    rad=np.linalg.norm(off,axis=1)*dx; ix=np.argsort(rad); ix=ix[rad[ix]<=radii.max()]
    off=off[ix]; rad=rad[ix]
    sizes=np.searchsorted(rad,radii,side="right")
    return c,cats,kval,ij,radii,off,rad,sizes
def run_scale(d,setup_data,R,output):
    c,cats,kval,ij,radii,off,rad,sizes=setup_data
    K=[2*np.pi*fft.fftfreq(N,d=dx)[:,None,None],2*np.pi*fft.fftfreq(N,d=dx)[None,:,None],2*np.pi*fft.rfftfreq(N,d=dx)[None,None,:]]
    ksq=(K[0]**2+K[1]**2+K[2]**2).astype(np.float32);ksq[0,0,0]=1
    D=fft.rfftn(d,workers=2);D[0,0,0]=0;D[128,:,:]=0;D[:,128,:]=0;D[:,:,128]=0
    D*=np.exp(-.5*R**2*ksq)
    ds=fft.irfftn(D,s=(N,)*3,workers=2)
    dims=len(ij); total=np.zeros((dims,6)); internal=np.zeros((dims,3,6))
    kern=np.empty((len(off),6),dtype=np.float32); weights=np.array([1,2,2,1,2,1])
    direct=[]; uniform=[]; Qgrid=np.zeros_like(ds)
    zz,yy,xx=np.ogrid[:N,:N,:N]
    periodic_r2=(np.minimum(zz,N-zz)**2+np.minimum(yy,N-yy)**2+np.minimum(xx,N-xx)**2)*dx**2
    outside=periodic_r2>radii[0,1]**2
    shifted=np.roll(ds,tuple(-ij[0]),axis=(0,1,2))
    for k,(i,j) in enumerate([(0,0),(0,1),(0,2),(1,1),(1,2),(2,2)]):
        fac=(K[i]*K[j]/ksq).astype(np.float32)
        if i==j: fac-=np.float32(1/3)
        fac[0,0,0]=0;fac[128,:,:]=0;fac[:,128,:]=0;fac[:,:,128]=0
        a=fft.irfftn(D*fac,s=ds.shape,workers=2)
        total[:,k]=a[tuple(ij.T)]
        Qgrid+=np.float32(1.5*weights[k])*a*a
        g=fft.irfftn(fac,s=ds.shape,workers=2)
        kern[:,k]=g[tuple((off%N).T)]
        # Direct complement and full convolution at first center (not inferred from subtraction).
        direct.append((float(np.sum(g*shifted,dtype=np.float64)),
                       float(np.sum(g*shifted,where=outside,dtype=np.float64))))
        uniform.append(float(np.sum(kern[:sizes[0,1],k],dtype=np.float64)))
        del a,g,fac
    for k,pos in enumerate(ij):
        nmax=sizes[k,-1]
        vv=ds[tuple((off[:nmax]+pos).T)]
        contrib=np.cumsum(vv[:,None]*kern[:nmax],axis=0,dtype=np.float64)
        internal[k]=contrib[sizes[k]-1]
    external=total[:,None,:]-internal
    q=lambda a:1.5*np.sum(weights*a*a,axis=-1)
    qt=q(total); qi=q(internal); qe=q(external); cross=3*np.sum(weights*internal*external,axis=-1)
    err=np.max(abs(qt[:,None]-qi-qe-cross))
    trace=lambda a: a[...,0]+a[...,3]+a[...,5]
    direct=np.array(direct)
    checks=[dict(R=R,n=dims,mean_Q=float(Qgrid.mean()),var_delta=float(ds.var()),
                 max_total_trace=float(np.max(abs(trace(total)))),max_internal_trace=float(np.max(abs(trace(internal)))),
                 max_Q_split_abs_error=float(err),max_direct_total_abs_error=float(np.max(abs(direct[:,0]-total[0]))),
                 max_direct_external_abs_error=float(np.max(abs(direct[:,1]-external[0,1]))),
                 max_uniform_sphere_tensor=float(np.max(np.abs(uniform))),
                 median_center_snap_Mpc_h=float(np.median(np.linalg.norm((ij[:,::-1]+.5)*dx-c[:,:3],axis=1))),
                 max_center_snap_Mpc_h=float(np.max(np.linalg.norm((ij[:,::-1]+.5)*dx-c[:,:3],axis=1))))]
    rows=[]; individual=[]
    for a in range(dims):
        for b,L in enumerate([.5,1.,2.]):
            individual.append(dict(R=R,catalog=int(cats[a]),KL=float(kval[a]),Rv=float(c[a,3]),x=float(c[a,0]),y=float(c[a,1]),z=float(c[a,2]),L_Rv=L,Qtotal=qt[a],Qinternal=qi[a,b],Qexternal=qe[a,b],cross=cross[a,b]))
    for cat in [1,2,3]:
        for cut in [.1,.5]:
            mask=(cats==cat)&(kval>=cut)
            for b,L in enumerate([.5,1.,2.]):
                denom=qt[mask].sum()
                rows.append(dict(R=R,catalog=cat,KL=cut,L_Rv=L,n=int(mask.sum()),
                    Qinternal_sum_over_Qtotal=float(qi[mask,b].sum()/denom),
                    Qexternal_sum_over_Qtotal=float(qe[mask,b].sum()/denom),
                    cross_sum_over_Qtotal=float(cross[mask,b].sum()/denom),
                    fraction_Qexternal_gt_Qinternal=float(np.mean(qe[mask,b]>qi[mask,b])),
                    fraction_cross_negative=float(np.mean(cross[mask,b]<0)),
                    median_Qinternal=float(np.median(qi[mask,b])),median_Qexternal=float(np.median(qe[mask,b])),median_Qtotal=float(np.median(qt[mask]))))
    write(output/f"summary_R{R}.csv",rows);write(output/f"checks_R{R}.csv",checks);write(output/f"centers_R{R}.csv",individual)
    return rows,checks
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("input",type=Path);ap.add_argument("output",type=Path);ap.add_argument("--scale",type=int,choices=[8,16]);a=ap.parse_args()
    a.output.mkdir(exist_ok=True,parents=True)
    d,kl,roots=prepare(a.input);data=setup(kl,roots)
    for R in ([a.scale] if a.scale else [8,16]):run_scale(d,data,R,a.output)
