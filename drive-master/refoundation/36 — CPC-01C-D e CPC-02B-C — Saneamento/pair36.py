# Conditional covariance for Gaussian linear periodic boxes using shared standardized modes.
import numpy as np,pandas as pd
from cpc0102 import shape,norm,cut,kernel
from pathlib import Path
O=Path(__file__).parent
l=pd.read_csv(O/'linear_volume.csv');rows=[]
for R in [8.,16.]:
 k,k2,safe=kernel(64,200.);power=norm*shape(np.sqrt(k2))*np.exp(-R*R*k2);power[np.sqrt(k2)>=cut]=0;power[0,0,0]=0
 w=np.full(33,2.);w[0]=w[-1]=1.;shared_sum=(power**2*w).sum()
 for L1,L2 in [(200,400),(200,600),(400,600)]:
  a=l[(l.L==L1)&(l.R==R)].iloc[0];b=l[(l.L==L2)&(l.R==R)].iloc[0]
  va=a.sigma_discrete**2;vb=b.sigma_discrete**2
  vva=(2*va*a.linear_sigma_rel_sd_delta_method)**2;vvb=(2*vb*b.linear_sigma_rel_sd_delta_method)**2
  cov=2*shared_sum/(L1**3*L2**3)
  rho=cov/np.sqrt(vva*vvb)
  sdind=np.sqrt(vva/(4*va**2)+vvb/(4*vb**2));sdpaired=np.sqrt(sdind**2-2*cov/(4*va*vb))
  rows.append(dict(R=R,L1=L1,L2=L2,linear_variance_corr=rho,linear_log_sigma_diff_sd_independent=sdind,linear_log_sigma_diff_sd_paired=sdpaired))
pd.DataFrame(rows).to_csv(O/'pair_linear.csv',index=False);print(pd.DataFrame(rows).to_string(index=False))
