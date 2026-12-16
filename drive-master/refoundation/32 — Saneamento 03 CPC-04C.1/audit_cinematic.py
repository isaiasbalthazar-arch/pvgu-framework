import sys,zipfile,hashlib,json,io
from pathlib import Path
import numpy as np,pandas as pd
src=Path(sys.argv[1] if len(sys.argv)>1 else '/mnt/data/CF4_CPC04A.zip'); out=Path(sys.argv[2] if len(sys.argv)>2 else Path(__file__).parent);out.mkdir(exist_ok=True,parents=True)
with zipfile.ZipFile(src) as z:
 assert z.testzip() is None
 raw=z.read('CF4_All_Group_Velocities.csv');a=json.loads(z.read('CF4_auditoria.json'));meta=json.loads(z.read('CF4_metadata.json'))
sha=hashlib.sha256(raw).hexdigest();assert sha==a['sha256']; d=pd.read_csv(io.BytesIO(raw)).rename(columns=lambda x:x.removeprefix('kcf4allvel.')).rename(columns={'pgc':'PGC'});assert len(d)==38057 and d.PGC.is_unique
H=74.6;c=299792.458; L=np.log(10); D=10**((d.DMzp-25)/5);f=d.fV.to_numpy(float);pos=f>0;far=pos&(d.Vls>=3000);p=d.Vpwf.to_numpy();ds=(f-H*D)/(1+H*D/c);wf=np.full(len(d),np.nan);wf[pos]=f[pos]/(1+f[pos]/c)*np.log(f[pos]/(H*D[pos])); rows=[]
def stats(label,e,mask):
 e=np.asarray(e)[mask];return dict(test=label,n=len(e),median_abs=np.median(abs(e)),p95_abs=np.quantile(abs(e),.95),p99_abs=np.quantile(abs(e),.99),max_abs=max(abs(e)),fraction_le1=np.mean(abs(e)<=1),rmse=np.sqrt(np.mean(e**2)))
for mask,label in [(far,'far'),(pos,'positive'),(far&(d.PGC%2==0),'far_even'),(far&(d.PGC%2==1),'far_odd')]:
 for k in range(3):rows.append(stats(f'{label}_ln_div_ln10^{k}',wf/L**k-p,mask))
for name in ['Vls','Vcmb','Vhel','fV']:
 w=np.clip(d[name]/3000,0,1);e=(1-w)*d.Vpds+w*d.Vpwf-d.Vpec
 for mask,label in [(np.ones(len(d),bool),'all'),(d.Vls<3000,'near')]:rows.append(stats(f'{label}_ramp_{name}',e,mask))
rows.append(stats('DS_all',ds-d.Vpds,np.ones(len(d),bool)));pd.DataFrame(rows).to_csv(out/'comparisons.csv',index=False)
# Table 4, p.24, ten displayed IDs, manual numeric transcription (no selection by result).
t=pd.DataFrame([(12,-1098,-440,-440),(14,-451,-192,-192),(16,-883,-356,-356),(35,-629,-38,-508),(55,-711,-287,-287),(63,274,121,121),(68,911,421,421),(70,-2003,-762,-762),(75,-2565,-1013,-1013),(76,-351,-149,-149)],columns=['PGC','DS_2023','WF_2023','Vpec_2023']);calc=pd.DataFrame({'PGC':d.PGC,'DS_EDD':d.Vpds,'WF_EDD':p,'Vpec_EDD':d.Vpec,'WF_ln':wf,'WF_log10':wf/L,'WF_ln_div_ln10_sq':wf/L**2}); t=t.merge(calc,on='PGC',validate='one_to_one');t.to_csv(out/'table4_compare.csv',index=False)
w=np.clip(d.Vcmb/3000,0,1); pubmix=(1-w)*d.Vpds+w*d.Vpwf
# Physical reference: natural log, original published Local Sheet ramp; nonpositive f uses DS only. Never overwrite EDD.
wls=np.clip(d.Vls/3000,0,1);mix_ref=np.where(pos,(1-wls)*ds+wls*wf,ds);sigwf=np.where(pos,np.abs(f/(1+f/c))*L/5*d.eDM,np.nan);sigwf=np.where(d.eDM>0,sigwf,np.nan)
q=calc.assign(Vls=d.Vls,Vcmb=d.Vcmb,fV=f,DMzp=d.DMzp,eDM=d.eDM,DS_ref=ds,Vpec_CMB_ramp_from_EDD=pubmix,Vpec_ln_LS_reference=mix_ref,sigma_WF_mu_only=sigwf,WF_defined=pos,far=far);q['abs_DS_residual']=abs(ds-d.Vpds);q['abs_WF_scaled_residual']=abs(wf/L**2-p);q.to_csv(out/'derived.csv',index=False);q.nlargest(10,'abs_DS_residual').to_csv(out/'ds_outliers.csv',index=False);q.nlargest(10,'abs_WF_scaled_residual').to_csv(out/'wf_outliers.csv',index=False)
summary=dict(version=meta['catalog']['version'],sha256=sha,n=len(d),far=int(far.sum()),nonpositive=int((~pos).sum()),nonpositive_wf_zero=int(((~pos)&(p==0)).sum()),nonpositive_vpec_ds=int(((~pos)&(d.Vpec==d.Vpds)).sum()),table4_n=len(t),table4_DS_equal=int((t.DS_2023==t.DS_EDD).sum()),table4_WF_equal=int((t.WF_2023==t.WF_EDD).sum()),table4_WF_log10_median_abs=float(np.median(abs(t.WF_2023-t.WF_log10))),table4_WF_log10_max_abs=float(max(abs(t.WF_2023-t.WF_log10))),table4_WF_ln_median_abs=float(np.median(abs(t.WF_2023-t.WF_ln))),cmb_ramp_le1=int((abs(pubmix-d.Vpec)<=1).sum()),far_std_wf_pub=float(np.std(p[far],ddof=1)),far_std_wf_ln=float(np.std(wf[far],ddof=1)),far_sigma_wf_median=float(np.nanmedian(sigwf[far])),slope=float(wf[far]@p[far]/(wf[far]@wf[far])),ln10=L)
(out/'summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2));print(pd.DataFrame(rows).to_string(index=False));print(t.to_string(index=False))
