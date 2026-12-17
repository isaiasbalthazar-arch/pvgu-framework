import numpy as np,pandas as pd,json,hashlib,itertools
from pathlib import Path
from threadpoolctl import threadpool_limits
import argparse
def main(base,out):
    out.mkdir(exist_ok=True,parents=True)
    nb=json.loads((base/'TTT_main.ipynb').read_text())
    ns={'np':np,'pd':pd};exec(''.join(nb['cells'][5]['source']),ns)
    expected=['da189f0123c2e9758109423862cd112b','202b31c625740eec8681ad5d463e3881','40acdca1d35c9315fe9dfe4178319b16']
    for name,h in zip(['TTT_main.ipynb','jG_Elliptical gas.txt','jR_Elliptical gas.txt'],expected):
        assert hashlib.md5((base/name).read_bytes()).hexdigest()==h
    g=ns['read_observed_galaxy_file'](base/'jG_Elliptical gas.txt')
    r,R=ns['read_reconstructed_spin_file'](base/'jR_Elliptical gas.txt',781,50)
    ix=np.flatnonzero(~g.MaNGA_ID.duplicated().to_numpy())
    g=g.iloc[ix].reset_index(drop=True);R=R[ix]
    G=g[['j_Gx','j_Gy','j_Gz']].to_numpy();x=g[['x_x','x_y','x_z']].to_numpy();q=g[['q_x','q_y','q_z']].to_numpy()
    G/=np.linalg.norm(G,axis=1)[:,None];R/=np.linalg.norm(R,axis=1)[:,None,:]
    rng=np.random.default_rng(9122027);perm=rng.permutation(len(g));tr,te=perm[:len(g)//2],perm[len(g)//2:]
    o=np.linalg.lstsq(G[tr],np.sum(G[tr]*x[tr],axis=1),rcond=None)[0]
    n=x-o;n/=np.linalg.norm(n,axis=1)[:,None]
    a=np.sum(G*n,axis=1);b=np.einsum('nc,ncr->nr',n,R)
    GP=G-a[:,None]*n;RP=R-b[:,None,:]*n[:,:,None]
    GP/=np.linalg.norm(GP,axis=1)[:,None];RP/=np.linalg.norm(RP,axis=1)[:,None,:]
    checks=[]
    for label,sl in [('train',tr),('heldout',te)]:
        for name,v in [('G',a[sl]),('R',b[sl])]:
            checks.append([label,name,len(sl),*o,np.median(abs(v)),np.max(abs(v))])
    pd.DataFrame(checks,columns=['split','vector','n_gal','ox','oy','oz','median_abs_los','max_abs_los']).to_csv(out/'projection_checks.csv',index=False)
    m=g.mass_group.to_numpy();w=g.beta_TT.to_numpy()**.5
    cuts=np.r_[m.min(),np.quantile(m,np.arange(1,6)/6),m.max()]
    aa=np.zeros(len(g));bb=np.zeros(len(g));raw=np.zeros(len(g));bid=np.zeros(len(g),int)
    bins=[]
    for j in range(6):
        mask=(m>=cuts[j])&((m<=cuts[j+1]) if j==5 else (m<cuts[j+1]))
        rq=(np.median(10**m[mask])/(2.7756e11*.258/.72)*3/(4*np.pi))**(1/3)
        k=np.argmin(abs(r-.8*rq));ww=w[mask]/w[mask].sum()
        aa[mask]=ww*np.sum(GP[mask]*RP[mask,:,k],axis=1)
        bb[mask]=ww*np.sum(np.cross(n[mask],GP[mask])*RP[mask,:,k],axis=1)
        raw[mask]=ww*np.sum(G[mask]*R[mask,:,k],axis=1);bid[mask]=j
        bins.append([j+1,mask.sum(),r[k],raw[mask].sum(),aa[mask].sum()])
    pd.DataFrame(bins,columns=['bin','n','scale','raw_mu','projected_mu']).to_csv(out/'bins.csv',index=False)
    rows=[];N=40000
    # fixed-scale statistic: sum of five bin means; no post hoc optimization.
    # independently rotate each galaxy or all tangent vectors in a spatial block by one common angle.
    # conditional nulls, not realistic mocks. analytic variances used.
    def test(sample,coords,L,offset,mode,sel):
        A=aa[sel];B=bb[sel]
        if L==0: group=np.arange(len(A))
        else: _,group=np.unique(np.floor(coords[sel]/L+np.array(offset)).astype(int),axis=0,return_inverse=True)
        t=np.bincount(group,weights=A);u=np.bincount(group,weights=B)
        obs=t.sum();sd=np.sqrt(np.sum(t*t) if mode=='sign' else .5*np.sum(t*t+u*u))
        count=0
        for start in range(0,N,1000):
            size=(min(1000,N-start),len(t))
            if mode=='sign':
                null=(rng.integers(0,2,size=size,dtype=np.int8)*2-1)@t
            else:
                phi=rng.uniform(0,2*np.pi,size=size)
                null=np.cos(phi)@t+np.sin(phi)@u
            count+=np.count_nonzero(null>=obs)
        rows.append([sample,L,*offset,mode,len(t),obs,sd,obs/sd,count,N,(count+1)/(N+1)])
    with threadpool_limits(limits=1):
        for sample,sel in [('five_bins',bid>0),('six_bins',bid>=0)]:
            for mode in ['sign','angle']:
                test(sample,x,0,(0,0,0),mode,sel)
                for L in [20,40,80]:
                    for offset in itertools.product([0,.5],repeat=3):
                        test(sample,x,L,offset,mode,sel)
    pd.DataFrame(rows,columns=['sample','block','ox','oy','oz','mode','n_blocks','observed','null_sd_exact','Z','exceedances','N','p_MC']).to_csv(out/'nulls.csv',index=False)
    print(pd.DataFrame(checks));print(pd.DataFrame(bins))
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('base',type=Path);ap.add_argument('out',type=Path);a=ap.parse_args();main(a.base,a.out)
