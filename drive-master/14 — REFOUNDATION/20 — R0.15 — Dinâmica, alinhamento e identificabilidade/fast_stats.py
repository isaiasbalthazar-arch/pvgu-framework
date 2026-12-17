import numpy as np
from scipy import ndimage
from transitions import boundary

def stats(tag,R,kind,cond,gcond,primary,secondary,sign,mask):
 b=boundary(sign); near=b&mask; far=~ndimage.binary_dilation(b,iterations=1)&mask
 nc=int(near.sum());fc=int(far.sum());cut=np.quantile(gcond[near|far],[.25,.5,.75]); db0=np.floor(cond[near]*10).astype(np.int32)*4+np.searchsorted(cut,gcond[near],side='right');db1=np.floor(cond[far]*10).astype(np.int32)*4+np.searchsorted(cut,gcond[far],side='right')
 shared=np.intersect1d(db0,db1);rows=[];blocks=[]
 for name,a in [('primary',primary),('secondary',secondary)]:
  a0=a[near];a1=a[far];m0=float(np.median(a0));m1=float(np.median(a1));w=[];x=[];y=[]
  for c in shared:
   aa=a0[db0==c];bb=a1[db1==c]
   if min(len(aa),len(bb))<20:continue
   w.append(len(aa));x.append(float(np.median(aa)));y.append(float(np.median(bb)))
  M0=np.average(x,weights=w) if w else np.nan;M1=np.average(y,weights=w) if w else np.nan
  rows.append(dict(dataset=tag,R=R,interface=kind,metric=name,n_near=nc,n_far=fc,median_near=m0,median_far=m1,raw_ratio=m0/m1 if m1 else np.nan,matched_strata=len(w),matched_near=sum(w),coverage=sum(w)/nc if nc else np.nan,weighted_stratum_median_near=M0,weighted_stratum_median_far=M1,matched_ratio=M0/M1 if M1 else np.nan))
  for idx in np.ndindex(*(2,)*cond.ndim):
   sl=tuple(slice(i*n//2,(i+1)*n//2) for i,n in zip(idx,cond.shape));av=a[sl];n=near[sl];f=far[sl];nn=int(n.sum());nf=int(f.sum())
   if min(nn,nf)>=20:
    md0=float(np.median(av[n]));md1=float(np.median(av[f]));blocks.append(dict(dataset=tag,R=R,interface=kind,metric=name,block=''.join(map(str,idx)),n_near=nn,n_far=nf,raw_ratio=md0/md1 if md1 else np.nan))
 return rows,blocks
