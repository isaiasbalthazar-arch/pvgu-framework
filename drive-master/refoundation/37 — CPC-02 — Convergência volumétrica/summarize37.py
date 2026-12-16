import pathlib,pandas as pd,numpy as np,json,hashlib,csv
P=pathlib.Path(__file__).resolve().parent
old=pd.read_csv(P/'dependencies/results.csv'); old=old[old.case.isin(['volume400','volume600'])].copy();old['origin']='Marco36'
new=pd.read_csv(P/'results.csv') if (P/'results.csv').exists() else old.iloc[:0].drop(columns='origin');new['origin']='Marco37'
allr=pd.concat([old,new],ignore_index=True).sort_values(['seed','L','R']);assert not allr.duplicated(['seed','L','R']).any()
allr.to_csv(P/'comparacao_volumes.csv',index=False)
rows=[]; metrics=['M_L','sigma','q1','q2','q3','q4']
def compare(a,b,seed,R,kind,n):
 d={m:float(b[m]-a[m]) for m in metrics};dm=100*d['M_L']/a['M_L'];ds=100*d['sigma']/a['sigma'];dq=max(abs(d[m]) for m in metrics[2:]);return dict(kind=kind,seed=seed,R=R,n_pairs=n,M_L400=a['M_L'],M_L600=b['M_L'],sigma400=a['sigma'],sigma600=b['sigma'],signed_delta_M_pct=dm,signed_delta_sigma_pct=ds,max_delta_quartile=dq,**{f'delta_{m}':d[m] for m in metrics[2:]},pass_M=abs(dm)<=1,pass_sigma=abs(ds)<=5,pass_quartile=dq<=.02)
for R in [8.,16.]:
 a=allr[(allr.R==R)&(allr.L==400)].set_index('seed');b=allr[(allr.R==R)&(allr.L==600)].set_index('seed');seeds=a.index.intersection(b.index)
 for s in seeds:rows.append(compare(a.loc[s],b.loc[s],s,R,'par',1))
 if len(seeds):rows.append(compare(a.loc[seeds,metrics].mean(),b.loc[seeds,metrics].mean(),'media',R,'media',len(seeds)))
t=pd.DataFrame(rows);t['pass_all']=t[['pass_M','pass_sigma','pass_quartile']].all(axis=1);t.to_csv(P/'triagem.csv',index=False)
stats=[]
for R,x in t[t.kind=='par'].groupby('R'):
 for col in ['signed_delta_M_pct','signed_delta_sigma_pct','max_delta_quartile']:
  vals=x[col];stats.append(dict(R=R,metric=col,n=len(vals),mean=vals.mean(),sd=vals.std(ddof=1),minimum=vals.min(),maximum=vals.max()))
pd.DataFrame(stats).to_csv(P/'dispersao_entre_sementes.csv',index=False)
checks=dict(new_runs=len(new)//2,complete_pairs=int((t.kind=='par').sum()//2),mass_max=float(allr.mass_error.max()),mc16_max=float(allr.identity_error.max()),parseval_max=float(allr.parseval_rel.max()),init_min=float(allr.initial_corr.min()),init_max=float(allr.initial_corr.max()))
checks['checks_pass']=checks['mass_max']<1e-6 and checks['mc16_max']<1e-5 and checks['parseval_max']<1e-5
checks['operational_pass']=checks['complete_pairs']==3 and bool(t.pass_all.all()) and checks['checks_pass']
(P/'audit.json').write_text(json.dumps(checks,indent=2));print(t.to_string(index=False));print(pd.DataFrame(stats).to_string(index=False));print(checks)
