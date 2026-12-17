"""E06: invariants, directional scattering on prescribed planar background, published lensing summaries. No observational fit to lambda_W."""
import numpy as np
from scipy.integrate import solve_ivp
from scipy.stats import norm
from pathlib import Path
import csv
P=Path(__file__).resolve().parent

def save(name,rows):
    with (P/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def inv(E):
    I2=np.trace(E@E); I3=np.trace(E@E@E)
    return I2,I3,np.sqrt(6)*I3/I2**1.5

def scatter(eps,theta,omega=2.,bound=10.,tol=1e-10,canonical=False):
    k=omega*np.cos(np.deg2rad(theta)); b=bound
    def F(x): return 1+eps*np.exp(-x*x/2)
    def rhs(x,y):
        f=F(x); fx=-x*(f-1); fxx=(x*x-1)*(f-1)
        if canonical:
            U=fxx/(2*f)-fx*fx/(4*f*f)
            return [y[1],(U-k*k)*y[0]]
        return [y[1]/f,-k*k*f*y[0]]
    y0=np.array([1,1j*k],complex)*np.exp(1j*k*b)
    if not canonical:y0[1]*=F(b)
    sol=solve_ivp(rhs,(b,-b),y0,method='DOP853',rtol=tol,atol=tol*.01)
    if not sol.success:raise RuntimeError(sol.message)
    u,v=sol.y[:,-1]; v=v if canonical else v/F(-b)
    A=(u+v/(1j*k))/2*np.exp(1j*k*b)
    B=(u-v/(1j*k))/2*np.exp(-1j*k*b)
    R=abs(B/A)**2; T=1/abs(A)**2
    return R,T,abs(R+T-1)

def main():
    rng=np.random.default_rng(20261207)
    Es={'A':np.diag([2,-1,-1])/np.sqrt(6),'B':np.diag([1,0,-1])/np.sqrt(2),'minus_A':-np.diag([2,-1,-1])/np.sqrt(6)}
    rot,_=np.linalg.qr(rng.normal(size=(3,3)));Es['rotated_A']=rot@Es['A']@rot.T
    rows=[]
    for label,E in Es.items():
        i2,i3,j=inv(E);ev=np.linalg.eigvalsh(E)
        rows.append(dict(case=label,I2=i2,I3=i3,J3=j,W_electric=8*i2,eig_min=ev[0],eig_mid=ev[1],eig_max=ev[2],direction_x=E[0,0],direction_y=E[1,1],direction_z=E[2,2]))
    save('tidal_invariants.csv',rows)
    # isotropic angular ensemble: <(nEn)^2>=2I2/15 for tracefree E
    n=rng.normal(size=(300000,3));n/=np.linalg.norm(n,axis=1)[:,None]
    angular=[]
    for label,E in Es.items():
        a=np.einsum('ni,ij,nj->n',n,E,n)
        angular.append(dict(case=label,mean=a.mean(),mean_square=(a*a).mean(),mean_cube=(a*a*a).mean(),analytic_mean_square=2*inv(E)[0]/15,analytic_mean_cube=8*inv(E)[1]/105))
    save('directional_moments.csv',angular)
    rows=[]; checks=[]
    for eps in [0,.01,.1,.3]:
        for theta in [0,15,30,45,60,70,75,80,85,88,89]:
            R,T,err=scatter(eps,theta)
            rows.append(dict(eps=eps,theta_deg=theta,k_normal_L=2*np.cos(np.deg2rad(theta)),R=R,T=T,flux_error=err))
            if eps in [0,.1,.3] and theta in [0,60,80,89]:
                r,t,e=scatter(eps,theta,bound=12,tol=1e-12,canonical=True)
                checks.append(dict(eps=eps,theta_deg=theta,R_canonical=r,T_canonical=t,delta_R=abs(r-R),delta_T=abs(t-T),flux_error=e))
    save('scattering.csv',rows); save('checks.csv',checks)
    # Published compressed measurements; symmetric Gaussian approximation, no joint covariance.
    obs=[]
    for sample,v,lo,hi in [('red',.303,.079,.080),('blue',.217,.159,.160)]:
        sig=(lo+hi)/2; z=v/sig
        obs.append(dict(sample=sample,fh=v,err_minus=lo,err_plus=hi,sigma_approx=sig,z_null=z,p_two_sided=2*norm.sf(abs(z)),lo95=v-1.96*sig,hi95=v+1.96*sig,source='Schrabback et al. 2021 doi:10.1051/0004-6361/202037670'))
    save('lensing_published_summary.csv',obs)
    print('INVARIANTS',[(r['case'],r['I2'],r['J3']) for r in csv.DictReader((P/'tidal_invariants.csv').open())])
    print('ANGULAR',angular)
    print('SCATTER eps=.1',[(r['theta_deg'],r['R']) for r in rows if r['eps']==.1])
    print('MAX flux error',max(r['flux_error'] for r in rows),'MAX delta R',max(r['delta_R'] for r in checks),'MAX delta T',max(r['delta_T'] for r in checks))
    print('OBS',obs)
if __name__=='__main__':main()
