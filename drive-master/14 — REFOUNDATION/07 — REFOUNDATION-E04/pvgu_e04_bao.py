"""E04 empirical gate: DESI DR2 Table 4, arXiv:2503.14738v3.
Constant classical scalar branch: Weyl kinetic coupling invisible to FLRW BAO.
Block covariance approximation from rounded published values; not official full likelihood.
"""
from pathlib import Path
import numpy as np
from scipy.integrate import quad
from scipy.linalg import block_diag, cholesky, solve_triangular
from scipy.optimize import least_squares
from scipy.stats import chi2
import csv
HERE=Path(__file__).resolve().parent
# tracer,z, DM/rd (or DV/rd for BGS), sigma, DH/rd, sigma, correlation
rows=[('BGS',.295,7.942,.075,None,None,None),('LRG1',.510,13.588,.167,21.863,.425,-.459),('LRG2',.706,17.351,.177,19.455,.330,-.404),('LRG3+ELG1',.934,21.576,.152,17.641,.193,-.416),('ELG2',1.321,27.601,.318,14.176,.221,-.434),('QSO',1.484,30.512,.760,12.817,.516,-.500),('Lya',2.330,38.988,.531,8.632,.101,-.431)]
y=[]; blocks=[]; labels=[]
for name,z,d,s,h,t,r in rows:
    y.append(d);labels.append((name,z,'DV/rd' if h is None else 'DM/rd',s))
    if h is None: blocks.append(np.array([[s*s]]))
    else:
        y.append(h);labels.append((name,z,'DH/rd',t));blocks.append(np.array([[s*s,r*s*t],[r*s*t,t*t]]))
y=np.array(y); C=block_diag(*blocks); L=cholesky(C,lower=True)
def pred(p,eps=0):
    # eps cannot enter FLRW on constant-scalar branch. Flat, neglect radiation at z<2.4.
    om,B=p # B=c/(H0 rd)
    E=lambda z: np.sqrt(om*(1+z)**3+1-om)
    out=[]
    for name,z,d,s,h,t,r in rows:
        dm=B*quad(lambda zz:1/E(zz),0,z,epsabs=1e-12,epsrel=1e-12)[0]; dh=B/E(z)
        out.extend([(z*dm**2*dh)**(1/3)] if h is None else [dm,dh])
    return np.array(out)
def res(p,eps=0): return solve_triangular(L,pred(p,eps)-y,lower=True)
fit=least_squares(res,[.3,30.],bounds=([.05,15],[.7,50]),xtol=1e-13,gtol=1e-12,ftol=1e-13)
v=float(res(fit.x)@res(fit.x)); cov=np.linalg.inv(fit.jac.T@fit.jac)
planck=[.315,299792.458/(67.4*147.09)]; vp=float(res(planck)@res(planck))
print('fit',fit.x,'std_local',np.sqrt(np.diag(cov)), 'H0rd',299792.458/fit.x[1], 'chi2',v,'dof',len(y)-2,'p',chi2.sf(v,len(y)-2))
print('Planck fixed',planck,'chi2',vp,'n',len(y))
for eps in [-.1,0,.1,.3]:
    print('epsilon',eps,'chi2',float(res(fit.x,eps)@res(fit.x,eps)),'max_delta',np.max(np.abs(pred(fit.x,eps)-pred(fit.x,0))))
with (HERE/'pvgu_e04_bao_results.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['tracer','z','observable','observed','sigma','lcdm_fit','e04_constant_scalar','planck_fixed','marginal_pull_fit'])
    for (name,z,o,s),a,b,d in zip(labels,y,pred(fit.x),pred(planck)):
        w.writerow([name,z,o,a,s,b,b,d,(a-b)/s])
with (HERE/'pvgu_e04_bao_data.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['tracer','z','DM_or_DV_over_rd','sigma','DH_over_rd','sigma_DH','rho']);w.writerows(rows)
np.savetxt(HERE/'pvgu_e04_bao_covariance.csv',C,delimiter=',')
