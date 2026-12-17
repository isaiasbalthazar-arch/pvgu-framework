"""E03: fixed Schwarzschild scalar scattering. Units r_s=1; epsilon=12*zeta/(Mstar*r_s)^4.
Run: python pvgu_refoundation_e03.py. Requires numpy, scipy. Outputs CSV beside script.
"""
import numpy as np
from scipy.special import wrightomega
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares
from pathlib import Path
import csv
OUT=Path(__file__).resolve().parent

def coefficients(s,e,l):
    x=1+wrightomega(s-1)
    f=(x-1)/x; fp=1/x**2
    t=e/x**6; F=1+t
    h=-3*t/(x*F)
    hp=3*t/(x*x*F)+18*t/(x*x*F**2)
    V0=f*(l*(l+1)/x**2+1/x**3)
    U=f*f*(2*h/x+hp+h*h)+f*fp*h
    return F,f,h,V0,U

def scattering(w,e,l,representation='canonical',tol=2e-10,outer=1):
    if e<=-1 or w<=0: raise ValueError('epsilon > -1 and frequency > 0 required')
    a=-30.; b=outer*max(160.,35/w)
    F,f,h,_,_=coefficients(a,e,l)
    z=np.exp(-1j*w*a)
    if representation=='direct':
        initial=[z/np.sqrt(F),(-1j*w-f*h)*z/np.sqrt(F)]
        def rhs(s,y):
            F,f,h,V0,U=coefficients(s,e,l)
            D=2*f*h; x=1+wrightomega(s-1)
            return [y[1],-D*y[1]+(V0+D*f/x-w*w)*y[0]]
    else:
        initial=[z,-1j*w*z]
        def rhs(s,y):
            F,f,h,V0,U=coefficients(s,e,l)
            return [y[1],(V0+U-w*w)*y[0]]
    sol=solve_ivp(rhs,(a,b),initial,method='DOP853',rtol=tol,atol=tol*.1)
    if not sol.success: raise RuntimeError(sol.message)
    u,du=sol.y[:,-1]
    if representation=='direct':
        F,f,h,_,_=coefficients(b,e,l)
        u,du=np.sqrt(F)*u,np.sqrt(F)*(du+f*h*u)
    inc=.5*(u+1j*du/w)*np.exp(1j*w*b)
    ref=.5*(u-1j*du/w)*np.exp(-1j*w*b)
    R=abs(ref/inc)**2; T=1/abs(inc)**2
    return dict(epsilon=e,l=l,w=w,representation=representation,R=R,T=T,phase_ref=np.angle(ref/inc),flux_error=abs(R+T-1),outer=b)

def ringdown(e,l,ds=.10):
    s=np.arange(-150,180+ds/2,ds); dt=ds*.5
    F,f,h,V0,U=coefficients(s,e,l); V=V0+U
    u=np.exp(-((s-5)/2)**2); prev=u+.5*dt**2*(np.gradient(np.gradient(u,ds),ds)-V*u)
    ix=np.argmin(abs(s-12)); tt=[]; yy=[]
    for j in range(round(90/dt)):
        tt.append(j*dt); yy.append(u[ix])
        nxt=2*u-prev; nxt[1:-1]+=dt**2*((u[2:]-2*u[1:-1]+u[:-2])/ds**2-V[1:-1]*u[1:-1]); nxt[[0,-1]]=0
        prev,u=u,nxt
    t=np.array(tt); y=np.array(yy); out=[]
    for start in [20,25,30,35]:
        mask=(t>=start)&(t<=start+24); q=t[mask]-start; d=y[mask]; d=d/max(abs(d))
        def residual(p):
            A,B,w,g=p; return np.exp(-g*q)*(A*np.cos(w*q)+B*np.sin(w*q))-d
        fit=least_squares(residual,[d[0],0,0.97,.19],bounds=([-3,-3,.4,.01],[3,3,1.5,.6]))
        out.append((start,fit.x[2],fit.x[3],np.sqrt(np.mean(fit.fun**2))))
    return out

def main():
    rows=[]
    for l in (0,1,2):
        for w in (.02,.1,.3,.5,.8,1.0):
            for e in (-.1,0,.1,.3):
                rows.append(scattering(w,e,l))
    checks=[]
    for l,w,e in [(0,.1,.1),(0,.3,.3),(1,.5,-.1),(2,.8,.1),(2,1,.3)]:
        m1=scattering(w,e,l,'direct'); m2=scattering(w,e,l); conv=scattering(w,e,l,tol=2e-12,outer=2)
        checks.append((l,w,e,abs(m1['T']-m2['T']),abs(np.angle(np.exp(1j*(m1['phase_ref']-m2['phase_ref'])))),abs(conv['T']-m2['T']),abs(np.angle(np.exp(1j*(conv['phase_ref']-m2['phase_ref']))))))
    for w in (.005,.01):
        for e in (-.1,0,.1,.3): rows.append(scattering(w,e,0,outer=2))
    with open(OUT/'pvgu_e03_scattering.csv','w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    with open(OUT/'pvgu_e03_checks.csv','w',newline='') as f:
        writer=csv.writer(f);writer.writerow(['l','w','epsilon','equivalence_T','equivalence_phase','outer_and_tol_T','outer_and_tol_phase']);writer.writerows(checks)
    print('rows',len(rows),'max flux error',max(r['flux_error'] for r in rows),flush=True)
    print('checks',checks,flush=True)
    for l,w in [(0,.005),(0,.01),(0,.1),(0,.3),(1,.5),(2,.8),(2,1.)]:
        print(l,w,[(r['epsilon'],r['T'],r['phase_ref']) for r in rows if r['l']==l and r['w']==w],flush=True)
    qr=[]
    for e in (-.1,0,.1,.3):
        for ds in (.1,.05):
            rr=ringdown(e,2,ds);print('ringdown',e,ds,rr,flush=True)
            qr.extend((e,ds,*r) for r in rr)
    with open(OUT/'pvgu_e03_ringdown.csv','w',newline='') as f:
        writer=csv.writer(f);writer.writerow(['epsilon','ds','fit_start','real_w','damping','normalized_rmse']);writer.writerows(qr)
if __name__=='__main__': main()
