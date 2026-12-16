import pandas as pd
from pathlib import Path
p=Path(__file__).parent;x=pd.read_csv(p/'results.csv');z=x[x.z==0];out=[]
for case,key in [('diagnostic','diag_N'),('joint_seed2','force_N'),('volume','L')]:
    v=z[z.case==case].groupby([key,'R'])[['M_L','sigma','q1','q2','q3','q4']].mean();a,b=sorted(v.index.get_level_values(0).unique())[-2:]
    for R in [8.,16.]:
        lo,hi=v.loc[(a,R)],v.loc[(b,R)];ml=abs(hi.M_L/lo.M_L-1)*100;sig=abs(hi.sigma/lo.sigma-1)*100;q=abs(hi[['q1','q2','q3','q4']]-lo[['q1','q2','q3','q4']]).max();out.append(dict(case=case,R=R,lo=a,hi=b,ML_change_pct=ml,sigma_change_pct=sig,quartile_max=q,pass_ML=ml<=1,pass_sigma=sig<=(5 if case=='volume' else 1),pass_quartile=q<=.02))
pd.DataFrame(out).to_csv(p/'triagem.csv',index=False)
z.to_csv(p/'final_epochs.csv',index=False)
y=z[z.case=='volume'].groupby(['L','R'])[['M_L','sigma','q1','q2','q3','q4']];y.agg(['mean','min','max']).to_csv(p/'volume_summary.csv')
