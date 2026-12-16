import sys, zipfile, json, hashlib, io
from pathlib import Path
import numpy as np
import pandas as pd

src=Path(sys.argv[1] if len(sys.argv)>1 else "CF4_CPC04A.zip")
out=Path(sys.argv[2] if len(sys.argv)>2 else "CPC04_results")
out.mkdir(parents=True,exist_ok=True)
with zipfile.ZipFile(src) as z:
    assert z.testzip() is None
    raw=z.read("CF4_All_Group_Velocities.csv")
    meta=json.loads(z.read("CF4_metadata.json"))
    audit=json.loads(z.read("CF4_auditoria.json"))
digest=hashlib.sha256(raw).hexdigest()
assert digest==audit["sha256"]
df=pd.read_csv(io.BytesIO(raw)).rename(columns=lambda x:x.removeprefix("kcf4allvel.")).rename(columns={"pgc":"PGC"})
assert set(df.columns)=={c["name"] for c in meta["columns"]} and df.columns.is_unique
assert len(df)==38057 and df.PGC.is_unique and not df.duplicated().any()
assert np.isfinite(df.to_numpy()).all()
def unit(l,b):
    l,b=np.deg2rad(l),np.deg2rad(b)
    return np.column_stack([np.cos(b)*np.cos(l),np.cos(b)*np.sin(l),np.sin(b)])
def angular(x,y):
    return np.rad2deg(np.arctan2(np.linalg.norm(np.cross(x,y),axis=1),np.sum(x*y,axis=1)))*3600
eq_to_gal=np.array([[-.0548755604,-.8734370902,-.4838350155],[.4941094279,-.4448296300,.7469822445],[-.8676661490,-.1980763734,.4559837762]])
g_to_sg=np.array([[-.7357425748,.6772612964,0],[-.0745537784,-.0809914713,.9939225904],[.6731453021,.7312711658,.1100812622]])
n=unit(df.sgl,df.sgb)
angle=angular(unit(df.RA,df.DE)@eq_to_gal.T@g_to_sg.T,n)
sg_err=np.linalg.norm(df[["SGX","SGY","SGZ"]].to_numpy()-n*df.Vls.to_numpy()[:,None],axis=1)
d=10**((df.DMzp.to_numpy()-25)/5)
sig=np.log(10)/5*d*df.eDM.to_numpy()
f=df.fV.to_numpy(float); vls=df.Vls.to_numpy(); c=299792.458; H=74.6
ds=(f-H*d)/(1+H*d/c)
wf=np.full(len(df),np.nan); pos=f>0
wf[pos]=f[pos]/(1+f[pos]/c)*np.log(f[pos]/(H*d[pos]))
mask=pos&(vls>=3000)
x=wf[mask]; y=df.Vpwf.to_numpy()[mask]
slope=float((x@y)/(x@x))
def q(x): return np.quantile(x,[.5,.95,.99,1]).tolist()
result=dict(version=meta["catalog"]["version"],sha256=digest,n=len(df),columns=len(df.columns),edm_zero=int((df.eDM==0).sum()),fv_nonpositive=int((~pos).sum()),hi_zero=int((df.Hi==0).sum()),distance_max_abs_error=float(np.max(abs(df.D-d))),sg_velocity_error_quantiles=q(sg_err),equatorial_sg_angle_arcsec_quantiles=q(angle),angle_gt_1arcsec=int((angle>1).sum()),H0_reference=H,ds_abs_residual_quantiles=q(abs(ds-df.Vpds)),far_n=int(mask.sum()),far_slope=slope,far_inverse_slope=1/slope,far_pearson=float(np.corrcoef(x,y)[0,1]),far_natural_abs_residual_quantiles=q(abs(x-y)),far_scaled_abs_residual_quantiles=q(abs(x*slope-y)),far_ln10_squared_abs_residual_quantiles=q(abs(x/np.log(10)**2-y)),far_pub_std=float(df.Vpec[mask].std()),far_wf_std=float(np.std(x,ddof=1)),far_vpec_equals_vpwf=int((df.Vpec[mask]==df.Vpwf[mask]).sum()),all_vpec_std=float(df.Vpec.std()))
(out/"audit.json").write_text(json.dumps(result,indent=2))
rows=[]
for lo,hi in [(0,50),(50,100),(100,200),(200,300),(300,500),(500,1000)]:
    s=(df.D>=lo)&(df.D<hi); valid=s&(df.eDM>0)
    rows.append(dict(D_min=lo,D_max=hi,n=int(s.sum()),n_positive_edm=int(valid.sum()),median_eDM=float(df.eDM[s].median()),median_sigma_D_Mpc_positive_edm=float(np.median(sig[valid])),north_galactic_fraction=float((df.glat[s]>0).mean()),Vpec_std=float(df.Vpec[s].std())))
pd.DataFrame(rows).to_csv(out/"shells.csv",index=False)
pd.DataFrame(dict(PGC=df.PGC,D_L_Mpc=d,sigma_D_linear_Mpc=np.where(df.eDM>0,sig,np.nan),SGX_D_L_Mpc=d*n[:,0],SGY_D_L_Mpc=d*n[:,1],SGZ_D_L_Mpc=d*n[:,2],SG_angle_error_arcsec=angle,SG_velocity_error_kms=sg_err,Vpds_published=df.Vpds,Vpds_recomputed=ds,Vpwf_published=df.Vpwf,Vpwf_ln_reference=wf,Vpec_published=df.Vpec,far_mask=mask)).to_csv(out/"derived.csv",index=False)
print(json.dumps(result,indent=2))
