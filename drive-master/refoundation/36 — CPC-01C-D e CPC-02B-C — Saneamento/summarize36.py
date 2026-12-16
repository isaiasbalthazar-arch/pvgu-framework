import pandas as pd,numpy as np,pathlib
O=pathlib.Path(__file__).parent;d=pd.read_csv(O/'results.csv');rows=[]
q=['q1','q2','q3','q4']
def compare(a,b,label,lim):
 for r in [8.,16.]:
  x=a[a.R==r];y=b[b.R==r]
  if x.empty or y.empty:continue
  x=x[['M_L','sigma']+q].mean();y=y[['M_L','sigma']+q].mean();dm=abs(y.M_L/x.M_L-1)*100;ds=abs(y.sigma/x.sigma-1)*100;dq=abs(y[q]-x[q]).max()
  rows.append(dict(control=label,R=r,M_L_a=x.M_L,M_L_b=y.M_L,sigma_a=x.sigma,sigma_b=y.sigma,delta_M_pct=dm,delta_sigma_pct=ds,max_delta_quartile=dq,pass_M=dm<=1,pass_sigma=ds<=lim,pass_quartile=dq<=.02))
for a,b,l in [('spatial96','spatial128_low','resolucao_corte_fixo'),('spatial128_low','spatial128_full','novos_modos'),('spatial96','spatial128_full','refinamento_completo'),('spatial128_full','temporal128','refinamento_temporal')]:compare(d[d.case==a],d[d.case==b],l,1)
for seed in sorted(d.seed.unique()):
 compare(d[(d.case=='volume200')&(d.seed==seed)],d[(d.case=='volume400')&(d.seed==seed)],f'volume_{seed}',5)
a=d[d.case=='volume200'];b=d[d.case=='volume400'];seeds=set(a.seed)&set(b.seed);compare(a[a.seed.isin(seeds)],b[b.seed.isin(seeds)],'volume_media_pares',5)
if 'volume600' in set(d.case):
 a=d[d.case=='volume400'];b=d[d.case=='volume600'];seeds=set(a.seed)&set(b.seed);compare(a[a.seed.isin(seeds)],b[b.seed.isin(seeds)],'volume400_600_pares',5)
out=pd.DataFrame(rows);out.to_csv(O/'triagem.csv',index=False);print(out.to_string(index=False));print('CONTROLES',d[['mass_error','identity_error','parseval_rel']].max().to_dict(),'initial',d.initial_corr.min(),d.initial_corr.max())
