import pathlib,json,numpy as np,pandas as pd
from threadpoolctl import threadpool_limits
from scipy.stats import norm
p=pathlib.Path('/mnt/data'); out=p/'memoria01'
nb=json.loads((p/'TTT_main.ipynb').read_text())
exec(''.join(nb['cells'][5]['source']))
g=read_observed_galaxy_file(p/'jG_Elliptical gas.txt')
r,R=read_reconstructed_spin_file(p/'jR_Elliptical gas.txt',781,50)
G=g[['j_Gx','j_Gy','j_Gz']].to_numpy()
G/=np.linalg.norm(G,axis=1)[:,None]
R/=np.linalg.norm(R,axis=1)[:,None,:]
W=g.beta_TT.to_numpy()**.5
N=40000
rows=[]; bins=[]; profiles=[]; spatial=[]
def summarize(label,method,obs,null):
    mu=null.mean(); sd=null.std(ddof=1); count=(null>=obs).sum()
    rows.append(dict(sample=label,method=method,observed_sum=obs,null_mean=mu,null_sd=sd,Z=(obs-mu)/sd,exceedances=count,N=len(null),p_MC=(count+1)/(len(null)+1)))
def run(label,sel):
    rng=np.random.default_rng(9122026)
    m=g.mass_group.to_numpy()[sel]; w=W[sel]; Gs=G[sel]; Rs=R[sel]
    cut=np.r_[m.min(),np.quantile(m,np.arange(1,6)/6),m.max()]
    massp=2.7756e11*.258/.72
    all_fixed=[]; all_max=[]; obs_fixed=[]; obs_max=[]; terms=np.zeros(len(sel))
    curve=np.einsum('nc,ncr,n->r',Gs,Rs,w)/w.sum()
    for rr,mu in zip(r,curve): profiles.append([label,rr,mu])
    for j in range(6):
        mask=(m>=cut[j])&((m<=cut[j+1]) if j==5 else (m<cut[j+1]))
        A=Gs[mask]; B=Rs[mask]; ww=w[mask]; ww=ww/ww.sum()
        med=np.log10(np.median(10**m[mask])); rq=(10**med/massp*3/(4*np.pi))**(1/3)
        ix=int(np.argmin(abs(r-.8*rq)))
        inds=np.arange(max(0,int(np.round(.5*rq/.2))-1), min(len(r)-1,int(np.round(1.1*rq/.2))-1)+1)
        cs=np.einsum('nc,ncr,n->r',A,B,ww)
        im=inds[np.argmax(cs[inds])]
        ii=np.unique(np.r_[ix,inds]); mat=(B[:,:,ii]*ww[:,None,None]).reshape(-1,len(ii))
        nf=[]; nm=[]
        for start in range(0,N,1000):
            perm=np.argsort(rng.random((min(1000,N-start),len(A))),axis=1)
            vals=A[perm].reshape(len(perm),-1)@mat
            nf.extend(vals[:,np.searchsorted(ii,ix)])
            nm.extend(vals[:,np.searchsorted(ii,inds)].max(axis=1))
        nf=np.array(nf);nm=np.array(nm)
        bins.append([label,j+1,len(A),med,rq,r[ix],cs[ix],r[im],cs[im],nf.mean(),nf.std(ddof=1),nm.mean(),nm.std(ddof=1)])
        if j>0:
            all_fixed.append(nf);all_max.append(nm);obs_fixed.append(cs[ix]);obs_max.append(cs[im])
            terms[mask]=ww*np.sum(A*B[:,:,ix],axis=1)
    summarize(label,'fixed_mass_permutation',sum(obs_fixed),np.sum(all_fixed,axis=0))
    summarize(label,'shared_scale_reoptimized',sum(obs_max),np.sum(all_max,axis=0))
    # joint fixed-scale sign reversal, preserves projected orientation axes; assumptions explicit.
    xyz=g[['x_x','x_y','x_z']].to_numpy()[sel]
    for L in [0,20,40,80]:
        if L==0: groups=np.arange(len(sel))
        else: _,groups=np.unique(np.floor(xyz/L).astype(int),axis=0,return_inverse=True)
        t=np.bincount(groups,weights=terms)
        null=[]
        for start in range(0,N,1000):
            signs=rng.integers(0,2,size=(min(1000,N-start),len(t)),dtype=np.int8)*2-1
            null.extend(signs@t)
        summarize(label,f'fixed_sign_flip_block_{L}',terms.sum(),np.array(null))
        spatial.append([label,L,len(t),np.count_nonzero(t),np.sqrt(np.sum(t*t))])
with threadpool_limits(limits=1):
    run('all_781',np.arange(len(g)))
    run('unique_767',np.flatnonzero(~g.MaNGA_ID.duplicated().to_numpy()))
pd.DataFrame(rows).to_csv(out/'controls.csv',index=False)
pd.DataFrame(bins,columns=['sample','bin','n','logmass_median','rq','r_fixed','mu_fixed','r_max_in_window','mu_max_in_window','null_fixed_mean','null_fixed_sd','null_max_mean','null_max_sd']).to_csv(out/'bins.csv',index=False)
pd.DataFrame(profiles,columns=['sample','r','mu']).to_csv(out/'profiles.csv',index=False)
pd.DataFrame(spatial,columns=['sample','block_Mpch','blocks_total','blocks_nonzero','exact_sign_null_sd']).to_csv(out/'spatial.csv',index=False)
print(pd.DataFrame(rows).to_string(index=False))
