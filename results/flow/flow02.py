import zipfile,csv,io,json,hashlib
import numpy as np
from pathlib import Path
BASE=Path.home()/"workspace/goals/corre-o-de-links-e-seo-do-universo-em-paradoxo/files"
OUT=BASE/"pvgu-flow02-2026-12-15"; OUT.mkdir(exist_ok=True)
rng=np.random.default_rng(20261215)
blob=BASE/"pvgu-sre-operacional/PVGU_SRE_2_0/data_cache/blobs/e22c99568fa7e2b5c0fc1f91f9aba34f666d865ba913a14d02aeaccea127c532"
z=zipfile.ZipFile(blob); raw=z.read("CF4_All_Group_Velocities.csv")
rows=list(csv.DictReader(io.StringIO(raw.decode())))
def c(k): return np.array([float(r['kcf4allvel.'+k]) for r in rows])
D,eDM,glat,glon=c('D'),c('eDM'),c('glat'),c('glon')
ra=np.deg2rad(c('RA')); de=np.deg2rad(c('DE'))  # RA/DE are degrees (metadata unit=deg)
n=np.c_[np.cos(de)*np.cos(ra),np.cos(de)*np.sin(ra),np.sin(de)]
# galactic unit vectors for direction reporting
gl,gb=np.deg2rad(glon),np.deg2rad(glat)
# rotation equatorial->galactic J2000 (standard matrix)
R_EG=np.array([[-0.0548755604,-0.8734370902,-0.4838350155],[0.4941094279,-0.4448296300,0.7469822445],[-0.8676661490,-0.1980763734,0.4559837762]])
def fit(mask,y,weights=None):
 X=np.c_[n[mask],np.ones(mask.sum())]; yy=y[mask]
 if weights is None:
  B=np.linalg.lstsq(X,yy,rcond=None)[0]; cov=None
 else:
  w=weights[mask]; XtW=X.T*w; cov=np.linalg.inv(XtW@X); B=cov@(XtW@yy)
 amp=float(np.linalg.norm(B[:3])); u=B[:3]/amp if amp else B[:3]
 dec=float(np.rad2deg(np.arcsin(u[2]))); ra_d=float(np.rad2deg(np.arctan2(u[1],u[0]))%360)
 ug=R_EG@u; gl_d=float(np.rad2deg(np.arctan2(ug[1],ug[0]))%360); gb_d=float(np.rad2deg(np.arcsin(ug[2])))
 out={"n":int(mask.sum()),"bulk_kms":amp,"B_eq_kms":[float(x) for x in B[:3]],"monopole_kms":float(B[3]),
      "direction":{"RA_deg":ra_d,"Dec_deg":dec,"gal_l_deg":gl_d,"gal_b_deg":gb_d}}
 if cov is not None: out["sigma_B_components_kms"]=[float(x) for x in np.sqrt(np.diag(cov)[:3])]
 return out,B
def sigma(H0=70,sigv=150,efloor=0.05):
 return np.sqrt((H0*D*np.log(10)/5*np.maximum(eDM,efloor))**2+sigv**2)
shells=[(0,25),(25,50),(50,75),(75,100),(100,150),(150,200),(200,300)]
cumul=[(0,50),(0,100),(100,200),(0,200)]
res={"classification":"EXPLORATORY_ONLY","confirmatory":"BLOCKED","boxes":0,
 "errata_FLOW01":{"issue":"RA unit is deg (range 0.0023-359.9976, metadata unit=deg) but FLOW-01 code used deg2rad(RA*15), treating RA as hours",
  "effect":"FLOW-01 amplitudes/directions/p-values as reported are invalid; original preserved, corrected reproduction in FLOW-02",
  "original_reported":{"D<50":85.8,"D<100":65.0,"100-200":14.6}},
 "data":{"catalog":"Cosmicflows-4 groups kcf4allvel","rows":len(rows),"csv_sha256":hashlib.sha256(raw).hexdigest(),
  "selection_primary":"finite D,V; |V|<3000 km/s; shells as listed; no other cut in primary",
  "estimator":"OLS/WLS V_i = monopole + B . nhat_i; |B| reported; monopole absorbs mean/selection offset",
  "weights_primary_sensitivity":"w=1/sigma_i^2, sigma_i^2=(H0 D ln10/5 max(eDM,0.05))^2+150^2, H0=70",
  "shuffle_null":"permute V among positions within shell, 2000 permutations, p=(1+#null>=obs)/2001",
  "multiple_tests":"7 non-overlapping shells primary family; Bonferroni and Benjamini-Hochberg reported"}}
V={k:c(k) for k in ['Vpec','Vpds','Vpwf']}
# A/B primary shells unweighted+weighted, shuffle
primary=[]
for lo,hi in shells:
 m=(D>=lo)&(D<hi)&(np.abs(V['Vpec'])<3000)
 unw,_=fit(m,V['Vpec']); w=1/sigma()**2; wei,Bw=fit(m,V['Vpec'],w)
 # shuffle unweighted and weighted (permute y, keep weights/positions)
 null_u=[];null_w=[]
 X=np.c_[n[m],np.ones(m.sum())]; y=V['Vpec'][m]; ww=w[m]
 pinv=np.linalg.pinv(X); XtW=X.T*ww; Minv=np.linalg.inv(XtW@X)@XtW
 for _ in range(2000):
  yp=rng.permutation(y)
  null_u.append(np.linalg.norm((pinv@yp)[:3])); null_w.append(np.linalg.norm((Minv@yp)[:3]))
 for d,null in [(unw,null_u),(wei,null_w)]:
  null=np.array(null); d["shuffle"]={"median":float(np.median(null)),"p95":float(np.percentile(null,95)),
   "p":float((1+(null>=d['bulk_kms']).sum())/2001),"n_perm":2000}
 # coverage/selection diagnostics D
 nm=n[m].mean(axis=0)
 diag={"mean_nhat_norm":float(np.linalg.norm(nm)),"frac_abs_glat_lt10":float(np.mean(np.abs(glat[m])<10)),
  "frac_abs_glat_lt20":float(np.mean(np.abs(glat[m])<20)),"median_eDM":float(np.median(eDM[m])),
  "median_sigma_kms":float(np.median(sigma()[m])),"condition_XtWX":float(np.linalg.cond((X.T*ww)@X))}
 primary.append({"shell_Mpc":[lo,hi],"unweighted":unw,"weighted":wei,"coverage":diag})
# BH/Bonferroni weighted primary
ps=np.array([x['weighted']['shuffle']['p'] for x in primary]); order=np.argsort(ps); bh=np.empty(len(ps)); prev=1
for rank,i in enumerate(order[::-1],start=1):
 j=len(ps)-rank; val=min(prev,ps[i]*len(ps)/(j+1)); bh[i]=val; prev=val
for x,p,b in zip(primary,ps,bh): x['weighted']['p_bonferroni']=float(min(1,p*len(ps))); x['weighted']['p_BH']=float(b)
res['FLOW02A_B_primary_shells']=primary
# cumulative corrected comparison
cum=[]
for lo,hi in cumul:
 m=(D>=lo)&(D<hi)&(np.abs(V['Vpec'])<3000)
 cum.append({"range_Mpc":[lo,hi],"unweighted":fit(m,V['Vpec'])[0],"weighted":fit(m,V['Vpec'],1/sigma()**2)[0]})
res['corrected_cumulative']=cum
# angular stability between adjacent shells and vs 0-50 weighted
def unit(d): b=np.array(d['B_eq_kms']); return b/np.linalg.norm(b)
angs=[]
for a,b in zip(primary,primary[1:]):
 angs.append({"shells":[a['shell_Mpc'],b['shell_Mpc']],"angle_deg":float(np.rad2deg(np.arccos(np.clip(unit(a['weighted'])@unit(b['weighted']),-1,1))))})
res['angular_stability_adjacent_weighted']=angs
# C sensitivity: columns, H0, sigv, efloor, clip
sens=[]
for lo,hi in [(0,50),(50,100),(100,200)]:
 entry={"range_Mpc":[lo,hi],"variants":{}}
 for col in V:
  m=(D>=lo)&(D<hi)&(np.abs(V[col])<3000)
  entry['variants'][col+'_unweighted']=fit(m,V[col])[0]
  entry['variants'][col+'_weighted']=fit(m,V[col],1/sigma()**2)[0]
 for label,sg in [('H0_75',sigma(75)),('sigv_0',sigma(70,0)),('sigv_300',sigma(70,300)),('efloor_0',sigma(70,150,0.0)),('efloor_0.15',sigma(70,150,0.15))]:
  m=(D>=lo)&(D<hi)&(np.abs(V['Vpec'])<3000); entry['variants']['Vpec_'+label]=fit(m,V['Vpec'],1/sg**2)[0]
 for clip in [1500,2000,5000]:
  m=(D>=lo)&(D<hi)&(np.abs(V['Vpec'])<clip); entry['variants'][f'Vpec_clip{clip}_weighted']=fit(m,V['Vpec'],1/sigma()**2)[0]
 sens.append(entry)
res['FLOW02C_sensitivity']=sens
# D masks/jackknife octants (galactic octants by glon/glat sign), hemispheres
maskres=[]
for lo,hi in [(0,50),(50,100),(100,200)]:
 base=(D>=lo)&(D<hi)&(np.abs(V['Vpec'])<3000); e={"range_Mpc":[lo,hi],"variants":{}}
 for label,mm in [('all',base),('abs_glat>10',base&(np.abs(glat)>10)),('abs_glat>20',base&(np.abs(glat)>20)),
                  ('glat>0',base&(glat>0)),('glat<0',base&(glat<0)),('eDM<0.3',base&(eDM<0.3)),('eDM>=0.3',base&(eDM>=0.3))]:
  e['variants'][label]=fit(mm,V['Vpec'],1/sigma()**2)[0]
 # jackknife leave-one-octant-out amplitude/direction spread
 amps=[];dirs=[]
 octant=(glon//90).astype(int)*2+(glat>0).astype(int)
 for o in range(8):
  mm=base&(octant!=o); d,_=fit(mm,V['Vpec'],1/sigma()**2); amps.append(d['bulk_kms']); dirs.append(unit(d))
 full=unit(e['variants']['all']); angs_j=[float(np.rad2deg(np.arccos(np.clip(full@d,-1,1)))) for d in dirs]
 e['jackknife_octants']={"amp_min":float(min(amps)),"amp_max":float(max(amps)),"amp_median":float(np.median(amps)),
  "max_angle_from_full_deg":float(max(angs_j)),"amps":[float(x) for x in amps]}
 maskres.append(e)
res['FLOW02D_masks_jackknife']=maskres
# E conventional comparison: DS vs WF columns (already), direction vs CMB dipole apex reference
apex_ra,apex_dec=np.deg2rad(167.94),np.deg2rad(-6.94)
apex=np.array([np.cos(apex_dec)*np.cos(apex_ra),np.cos(apex_dec)*np.sin(apex_ra),np.sin(apex_dec)])
res['FLOW02E_conventional']={"note":"Vpwf (Watkins-Feldman) vs Vpds (Davis-Scrimgeour) vs Vpec ramp in sensitivity table; density/tidal field FLOW-02F not executed: CF4 FITS WCS/units uncertified, quarantined",
 "angle_to_CMB_dipole_apex_deg_weighted_shells":[
  {"shell_Mpc":x['shell_Mpc'],"angle_deg":float(np.rad2deg(np.arccos(np.clip(unit(x['weighted'])@apex,-1,1))))} for x in primary]}
# G mocks LambdaCDM GRF at same positions, same errors/selection, estimator weighted+unweighted
# BBKS P(k), k in h/Mpc, sigma8=0.81, Gamma=0.21, h=0.7, f=0.48
kk=np.logspace(-4,1,4000); q=kk/0.21
T=np.log(1+2.34*q)/(2.34*q)*(1+3.89*q+(16.1*q)**2+(5.46*q)**3+(6.71*q)**4)**-0.25
Pshape=kk*T*T; x8=kk*8; W8=3*(np.sin(x8)-x8*np.cos(x8))/x8**3
Acoef=0.81**2/(np.trapz(Pshape*W8*W8*kk*kk,kk)/(2*np.pi**2)); Pk=Acoef*Pshape
sel=(D<300)&(np.abs(V['Vpec'])<3000); idx=np.where(sel)[0]
pos=(D[idx]*0.7)[:,None]*n[idx]  # Mpc/h
nmodes=600; logk=rng.uniform(np.log(0.003),np.log(0.5),nmodes); km=np.exp(logk)
# log-bin width approx
dk=km*(np.log(0.5/0.003)/nmodes); Pkm=np.interp(km,kk,Pk)
dirs=rng.normal(size=(nmodes,3)); dirs/=np.linalg.norm(dirs,axis=1)[:,None]
phase=pos@ (dirs*km[:,None]).T  # N x modes
radial=np.sum(dirs[None,:,:]*n[idx][:,None,:],axis=2)
C=np.sqrt((48.0**2/np.pi**2)*Pkm*dk)  # coefficient scale, see report derivation
Rmat=radial*np.cos(phase)*C[None,:]; Smat=-radial*np.sin(phase)*C[None,:]
sig=sigma()[idx]
mock_ranges=shells+cumul
# precompute estimator matrices per range (weighted/unweighted) mapping y_sel -> B
ests=[]
for lo,hi in mock_ranges:
 m=(D[idx]>=lo)&(D[idx]<hi); X=np.c_[n[idx][m],np.ones(m.sum())]; w=1/sig[m]**2
 Minv_w=np.linalg.inv((X.T*w)@X)@(X.T*w); pinv=np.linalg.pinv(X)
 ests.append((m,Minv_w,pinv))
nmock=300; mock_amps={f"{lo}-{hi}":{"weighted":[],"unweighted":[]} for lo,hi in mock_ranges}
for _ in range(nmock):
 a=rng.normal(size=nmodes); b=rng.normal(size=nmodes)
 y=Rmat@a+Smat@b+rng.normal(scale=sig)  # GRF radial velocity + distance-error noise
 for (lo,hi),(m,Mw,pu) in zip(mock_ranges,ests):
  mock_amps[f"{lo}-{hi}"]['weighted'].append(float(np.linalg.norm((Mw@y[m])[:3])))
  mock_amps[f"{lo}-{hi}"]['unweighted'].append(float(np.linalg.norm((pu@y[m])[:3])))
mock_summary={}
obs={}
for x in primary: obs[f"{x['shell_Mpc'][0]}-{x['shell_Mpc'][1]}"]=(x['weighted']['bulk_kms'],x['unweighted']['bulk_kms'])
for x in cum: obs[f"{x['range_Mpc'][0]}-{x['range_Mpc'][1]}"]=(x['weighted']['bulk_kms'],x['unweighted']['bulk_kms'])
for key,vals in mock_amps.items():
 mock_summary[key]={}
 for kind,oi in [('weighted',0),('unweighted',1)]:
  arr=np.array(vals[kind]); o=obs[key][oi]
  mock_summary[key][kind]={"mock_median":float(np.median(arr)),"mock_p95":float(np.percentile(arr,95)),
   "observed":float(o),"p_mock_ge_obs":float((1+(arr>=o).sum())/(nmock+1))}
res['FLOW02G_mocks_LCDM']={"n_mocks":nmock,"n_modes":nmodes,"model":"Gaussian linear velocity field, BBKS P(k) Gamma=0.21 sigma8=0.81 h=0.7 f=0.48, same positions/selection, Gaussian noise sigma_i as weights; no Malmquist/selection-function/systematics, approximate physical null",
 "summary":mock_summary}
res['FLOW02F']={"status":"NOT_EXECUTED","reason":"density/tidal fields not spatially certified (CF4 FITS no WCS/units, quarantined); not forced"}
res['verdict']="EXPLORATORY_ONLY; FLOW-01 original invalid due RA unit error; corrected FLOW-02 amplitudes estimator/column/mask sensitive; shuffle significance does not imply anomalous flow; compare mock LCDM p-values; no PVGU evidence established"
(OUT/'flow02_results.json').write_text(json.dumps(res,ensure_ascii=False,indent=2))
# CSV primary
with open(OUT/'flow02_shells.csv','w',newline='') as f:
 wr=csv.writer(f); wr.writerow(['shell_lo','shell_hi','n','amp_unweighted','p_shuffle_unw','amp_weighted','p_shuffle_w','p_bonferroni','p_BH','RA_deg','Dec_deg','gal_l','gal_b','monopole_w','mock_median_w','mock_p95_w','p_mock_w'])
 for x in primary:
  lo,hi=x['shell_Mpc']; mk=mock_summary[f'{lo}-{hi}']['weighted']; d=x['weighted']['direction']
  wr.writerow([lo,hi,x['weighted']['n'],x['unweighted']['bulk_kms'],x['unweighted']['shuffle']['p'],x['weighted']['bulk_kms'],x['weighted']['shuffle']['p'],x['weighted']['p_bonferroni'],x['weighted']['p_BH'],d['RA_deg'],d['Dec_deg'],d['gal_l_deg'],d['gal_b_deg'],x['weighted']['monopole_kms'],mk['mock_median'],mk['mock_p95'],mk['p_mock_ge_obs']])
print(json.dumps({"primary":[(x['shell_Mpc'],round(x['unweighted']['bulk_kms'],1),round(x['weighted']['bulk_kms'],1),x['weighted']['shuffle']['p'],x['weighted']['direction']) for x in primary],
"cum":[(x['range_Mpc'],round(x['unweighted']['bulk_kms'],1),round(x['weighted']['bulk_kms'],1)) for x in cum],
"mock":mock_summary,"angles":angs},indent=1))
