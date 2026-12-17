"""E18 follow-up, R0.17: matched-control profiles, spherical benchmark.
Uses the BORG posterior-mean density, not a joint realization. No inference of independent voids.
"""
import sys,csv,hashlib,io,tarfile
from pathlib import Path
import numpy as np
from scipy import fft,ndimage as ndi
from scipy.integrate import cumulative_trapezoid
sys.path.insert(0,str(Path(__file__).resolve().parent))
from e18_pilot_dependency import load,get_kl
P=Path(sys.argv[1]); O=Path(sys.argv[2]);O.mkdir(exist_ok=True)
dx=750/256; origin=np.array([700,375,50]); rr=np.linspace(0,2,21)
def save(name,rows):
    if not rows:return
    with (O/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(2**20),b''):h.update(b)
    return h.hexdigest()
inputs=[]
expected={'borg_sdss_density.tar.gz':'b9ccf0a1703c9a33b970538111576279da4cbc8c1104272dae53015c500acdc4','borg_sdss_tweb.tar.gz':'0a182385d580107a66224ab56748ee1a564b205f6001c81b6bec181e87f99239','borg_sdss_voids.tar.gz':'24eb457dd6efa0de33e02630deafeb7b28a2590b9d45d5ae6db3b5e3d51041a0','borg_sdss_velocity.tar.gz':'8c665df54ddc1d754c7773c742d1ad770987c545688d6ab055a56db98ed67380'}
for n,h in expected.items():
    a=P/n; actual=sha(a) if a.exists() else ''
    inputs.append(dict(file=n,bytes=a.stat().st_size if a.exists() else 0,sha256=actual,expected_sha256=h,match=actual==h))
save('input_audit.csv',inputs)
assert all(r['match'] for r in inputs[:3])
d,ranges=load(P/'borg_sdss_density.tar.gz',lambda d:(d['mean'],d['ranges']))
kl,kr=load(P/'borg_sdss_tweb.tar.gz',get_kl)
assert np.array_equal(ranges,kr) and np.allclose(ranges,[-700,50,-375,375,-50,700])
roots={}
with tarfile.open(P/'borg_sdss_voids.tar.gz','r|gz') as t:
    for m in t:
        for i in (1,2,3):
            if f'centers_central_constrained_{i}_' in m.name:
                c=np.loadtxt(io.BytesIO(t.extractfile(m).read()),usecols=(0,1,2,4,7,10,11))
                c=c[(c[:,5]==-1)&(c[:,6]==0)&(c[:,3]>=20)]
                margin=2*c[:,3]+24
                roots[i]=c[np.all((c[:,:3]>margin[:,None])&(c[:,:3]<750-margin[:,None]),axis=1)]
print('loaded', {i:len(c) for i,c in roots.items()},flush=True)
def sample(f,xyz):
    return ndi.map_coordinates(f,(xyz[...,::-1]/dx-.5).reshape(-1,3).T,order=1,mode='nearest',prefilter=False).reshape(xyz.shape[:-1])
def directions(n):
    ii=np.arange(n); z=1-2*(ii+.5)/n; phi=ii*np.pi*(3-np.sqrt(5))
    return np.column_stack([np.sqrt(1-z*z)*np.cos(phi),np.sqrt(1-z*z)*np.sin(phi),z])
def profiles(ds,Q,xyz,rv,n=256):
    dirs=directions(n)
    D=[]; A=[]; L=[]
    for r in rr:
        pos=xyz[:,None,:]+r*rv[:,None,None]*dirs[None,:,:]
        D.append(sample(ds,pos).mean(axis=1)); A.append(sample(Q,pos).mean(axis=1)); L.append(np.mean(sample(kl,pos)>=.5,axis=1))
    D=np.stack(D,axis=1);A=np.stack(A,axis=1);L=np.stack(L,axis=1)
    interior=np.zeros_like(D);interior[:,0]=D[:,0]
    interior[:,1:]=3*cumulative_trapezoid(D*rr**2,rr,axis=1)/rr[1:]**3
    # constant density exact integral, eliminate trapezoid's constant term bias
    norm=3*cumulative_trapezoid(rr**2,rr)/rr[1:]**3
    interior[:,1:]/=norm
    return D,A,L,(interior-D)**2
K=[2*np.pi*fft.fftfreq(256,d=dx)[:,None,None],2*np.pi*fft.fftfreq(256,d=dx)[None,:,None],2*np.pi*fft.rfftfreq(256,d=dx)[None,None,:]]
ksq=(K[0]**2+K[1]**2+K[2]**2).astype(np.float32);ksq[0,0,0]=1
D0=fft.rfftn(d,workers=2);del d
D0[0,0,0]=0;D0[128,:,:]=0;D0[:,128,:]=0;D0[:,:,128]=0
prof=[]; matches=[]; contrasts=[]; checks=[]; sphere=[]
for R in [8,16]:
    D=D0*np.exp(-.5*R**2*ksq)
    ds=fft.irfftn(D,s=(256,)*3,workers=2);Q=np.zeros_like(ds)
    for i in range(3):
        for j in range(i,3):
            fac=(K[i]*K[j]/ksq).astype(np.float32)
            if i==j:fac-=np.float32(1/3)
            a=fft.irfftn(D*fac,s=ds.shape,workers=2)
            Q+=np.float32(1.5*(1 if i==j else 2))*a*a
    del D,a,fac
    grad=np.zeros_like(ds)
    for j in range(3):
        a=np.gradient(ds,dx,axis=j);grad+=a*a
    np.sqrt(grad,out=grad);del a
    checks.append(dict(R=R,mean_Q=float(Q.mean()),var_delta=float(ds.var()),relative_error=float(Q.mean()/ds.var()-1)))
    for i,c in roots.items():
        xyz=c[:,:3];rv=c[:,3];kval=sample(kl,xyz);dv=sample(ds,xyz);gv=sample(grad,xyz)
        # fixed candidate bank per catalog/scale; no Q in matching; equal Rv.
        rng=np.random.default_rng(18172026+i)
        cand=[];match_idx=[];score=[]
        for j,(x,r) in enumerate(zip(xyz,rv)):
            v=rng.normal(size=(512,3));v/=np.linalg.norm(v,axis=1)[:,None]
            y=x+v*rng.uniform(2*r,4*r,size=(512,1))
            margin=2*r+24
            y=y[np.all((y>margin)&(y<750-margin),axis=1)]
            if not len(y):continue
            dk=np.abs(sample(kl,y)-kval[j]);dd=np.abs(sample(ds,y)-dv[j]);dg=np.abs(sample(grad,y)-gv[j])
            dr=np.abs(np.linalg.norm(y-origin,axis=1)-np.linalg.norm(x-origin))
            valid=(dk<=.10)&(dd<=.05)&(dg<=.01)&(dr<=25)
            if not valid.any():continue
            s=(dk/.10)**2+(dd/.05)**2+(dg/.01)**2+(dr/25)**2
            idx=np.argmin(np.where(valid,s,np.inf));cand.append(y[idx]);match_idx.append(j);score.append(s[idx])
        idx=np.array(match_idx,dtype=int); y=np.array(cand)
        Dv,Qv,Lv,Bv=profiles(ds,Q,xyz,rv)
        Dc,Qc,Lc,Bc=profiles(ds,Q,y,rv[idx]) if len(idx) else (None,)*4
        for cut in [.1,.5]:
            vv=kval>=cut; mm=vv[idx]; jj=idx[mm]
            # control can fall below threshold if within caliper; require both pass
            if len(jj):
                valid=sample(kl,y[mm])>=cut
                jj=jj[valid];kk=np.where(mm)[0][valid]
            else:kk=np.array([],dtype=int)
            matches.append(dict(R=R,catalog=i,KL=cut,n_voids=int(vv.sum()),n_matched=len(jj),coverage=len(jj)/max(1,vv.sum()),
              median_abs_delta_diff=float(np.median(abs(dv[jj]-sample(ds,y[kk])))) if len(jj) else np.nan,
              median_abs_KL_diff=float(np.median(abs(kval[jj]-sample(kl,y[kk])))) if len(jj) else np.nan))
            for z,r in enumerate(rr):
                q=Qv[vv,z];b=Bv[vv,z]
                prof.append(dict(R=R,catalog=i,KL=cut,r_Rv=r,n=int(vv.sum()),median_delta=float(np.median(Dv[vv,z])),median_Q=float(np.median(q)),median_Q_sph=float(np.median(b)),median_ratio_Q_sph_to_Q=float(np.median(b/np.maximum(q,1e-20))),fraction_sph_gt_Q=float(np.mean(b>q)),shell_KL_ge_05=float(np.mean(Lv[vv,z])),
                  n_matched=len(jj),matched_void_Q=float(np.median(Qv[jj,z])) if len(jj) else np.nan,control_Q=float(np.median(Qc[kk,z])) if len(jj) else np.nan,paired_median_Qdiff=float(np.median(Qv[jj,z]-Qc[kk,z])) if len(jj) else np.nan))
            if len(jj):
                for label,a,b in [('edge_minus_center',Qv[jj,10]-Qv[jj,0],Qc[kk,10]-Qc[kk,0]),('edge_minus_adjacent',Qv[jj,10]-.5*(Qv[jj,5]+Qv[jj,15]),Qc[kk,10]-.5*(Qc[kk,5]+Qc[kk,15]))]:
                    diff=a-b
                    contrasts.append(dict(R=R,catalog=i,KL=cut,contrast=label,n=len(jj),void_median=float(np.median(a)),control_median=float(np.median(b)),paired_median_diff=float(np.median(diff)),fraction_positive=float(np.mean(diff>0)),p10=float(np.percentile(diff,10)),p90=float(np.percentile(diff,90))))
            # spherical angular resolution check for a fixed subset
        print('done',R,i,'matched',len(idx),flush=True)
    save('profiles.csv',prof);save('matches.csv',matches);save('contrasts.csv',contrasts);save('checks.csv',checks)
print('complete',flush=True)
