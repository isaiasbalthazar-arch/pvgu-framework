"""GENESIS-02: synthetic numerical regression test, NOT observational evidence."""
import numpy as np
from scipy.integrate import cumulative_trapezoid, quad
from scipy.optimize import least_squares
from scipy.linalg import cholesky, solve_triangular
from scipy.special import logsumexp
from numpy.polynomial.legendre import leggauss
from scipy.stats import qmc
C_LIGHT=299792.458
nodes,weights=leggauss(64)
def H(z,p):
    h,o,*extra=p
    a,w=extra if extra else (0.,1.)
    return h*np.sqrt(o*(1+z)**3+1-o)*np.exp(a*np.sin(w*np.log1p(z)))
def mu(z,p,legacy=False):
    z=np.asarray(z)
    if legacy:
        g=np.linspace(.001,z.max()+.1,1000)
        dl=(1+g)*C_LIGHT*cumulative_trapezoid(1/H(g,p),g,initial=0)
        return np.interp(z,g,5*np.log10(np.maximum(dl,1e-10))+25)
    x=z[:,None]*(nodes+1)/2
    dl=(1+z)*C_LIGHT*z/2*np.sum(weights/H(x,p),axis=1)
    return 5*np.log10(dl)+25
rng=np.random.default_rng(20261207)
z=np.sort(np.r_[np.geomspace(.002,.025,35),np.geomspace(.026,2.0,165)])
C=.10**2*np.eye(len(z))+.02**2*np.exp(-abs(z[:,None]-z)/.15)
L=cholesky(C,lower=True)
true=(70,.3)
noise=L@rng.normal(size=len(z))
y=mu(z,true)+noise
bounds=[([50,.1],[90,.6]),([50,.1,-.1,.1],[90,.6,.1,5.1])]
def fit(y,legacy,k):
    lo,hi=bounds[k]; starts=[[70,.3]] if k==0 else [[70,.3,a,w] for a in [-.07,0,.07] for w in [.2,1.5,3,5]]
    def resid(p):return solve_triangular(L,y-mu(z,p,legacy),lower=True)
    out=min((least_squares(resid,s,bounds=(lo,hi),max_nfev=300) for s in starts),key=lambda r: np.dot(r.fun,r.fun))
    return np.dot(out.fun,out.fun),out.x
if __name__=='__main__':
    test=np.array([.0012,.002,.005,.01,.1,1,2.])
    p=[70,.3,.07,4.]
    ref=np.array([5*np.log10((1+t)*C_LIGHT*quad(lambda x:1/H(x,p),0,t,epsabs=1e-12)[0])+25 for t in test])
    print('quadrature max absolute error',np.max(abs(mu(test,p)-ref)))
    print('A=0 max difference',np.max(abs(mu(z,true)-mu(z,[70,.3,0,5]))))
    print('legacy errors (z, mag)',list(zip(test,mu(test,true,True)-mu(test,true))))
    for legacy in [False,True]:
      a,pa=fit(y,legacy,0); b,pb=fit(y,legacy,1)
      print('legacy',legacy,'chi2',a,b,'delta AIC',b-a+4,'delta BIC',b-a+2*np.log(len(z)),'params',pa,pb)
    # fixed seed, same correlated covariance and data for both hypotheses; positive injection
    yp=mu(z,[70,.3,.07,4])+noise
    a,pa=fit(yp,False,0); b,pb=fit(yp,False,1)
    print('injection chi2',a,b,'delta AIC',b-a+4,'delta BIC',b-a+2*np.log(len(z)),'params',pb)
    # Twenty independent synthetic LCDM realizations with identical redshift grid and covariance.
    rng_mc=np.random.default_rng(8726)
    results=[]
    for i in range(20):
        yy=mu(z,true)+L@rng_mc.normal(size=len(z))
        row=[]
        for old in (False,True):
            a,_=fit(yy,old,0); b,_=fit(yy,old,1)
            row.append(b-a+2*np.log(len(z)))
        results.append(row)
    arr=np.array(results)
    print('20 MOCKS: columns corrected, legacy')
    print('median',np.median(arr,axis=0),'range',arr.min(0),arr.max(0))
    print('PVGU preferred by BIC',np.sum(arr<0,axis=0))
    print('delta BIC < -10',np.sum(arr<-10,axis=0))
