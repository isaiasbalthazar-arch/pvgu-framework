"""E13: classical identifiability diagnostic; illustrative scattering scales, not constraints."""
import csv, math
from pathlib import Path
import numpy as np
from scipy.constants import G,c,hbar,k,parsec
from scipy.stats import chi2
p=Path(__file__).resolve().parent
Ms=1.98847e30
H0=67.4*1000/(1e6*parsec); Om=.315; z=.46
Wunit=12*(H0/c)**4*Om**2*(1+z)**6
rs=2*G*10*Ms/c**2; Wbh=12/rs**4
# Reference perturbative stress test, NOT an observational bound.
lam=.1/Wbh; eta=lam*Wunit

def save(name, rows):
    with (p/name).open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
scales=[]
for Lmpc in [.1,1,10,30]:
    L=Lmpc*1e6*parsec
    for A in [.39,1.11]:
        # First Born for F=1+eps*exp(-x^2/(2L^2)); R max at kL=.5
        eps=eta*A
        R=math.pi/(2*math.e)*eps**2
        scales.append(dict(L_Mpc_physical=Lmpc,A=A,epsilon=eps,f_peak_Hz=c/(4*math.pi*L),period_years=4*math.pi*L/c/(365.25*86400),R_peak_Born=R))
save('scattering_scales.csv',scales)
# Published MICROSCOPE result, simple approximate quadrature of statistical/systematic errors.
sigma=math.hypot(2.3,1.5); y=-1.5; chisq=(y/sigma)**2
# GW170817 reported speed interval, no attempt to derive a likelihood from interval.
rows=[]
for epsBH in [-.1,0,.01,.1]:
    rows.append(dict(epsilon_BH_reference=epsBH,lambda_m4=epsBH/Wbh,model_eotvos_1e15=0,chi2_microscope=chisq,delta_chi2=0,fisher_lambda=0,model_cT_minus_c_over_c=0))
save('null_likelihood.csv',rows)
hawking=[]
for m in [1e12,1e15,Ms,10*Ms,1e6*Ms]:
    r=2*G*m/c**2; temp=hbar*c**3/(8*math.pi*G*m*k)
    hawking.append(dict(mass_kg=m,rs_m=r,W_horizon_m_minus4=12/r**4,T_H_K=temp,epsilon_if_reference_lambda=lam*12/r**4))
save('hawking_scales.csv',hawking)
print(f'Wunit={Wunit:.12e} Wbh={Wbh:.12e} ratio={Wunit/Wbh:.12e}')
print(f'lambda_ref={lam:.12e} eta={eta:.12e}')
print(f'MICROSCOPE sigma={sigma:.8f} chi2={chisq:.8f} p={chi2.sf(chisq,1):.8f}; delta_chi2=0 exactly')
print('GW170817 published speed interval [-3e-15,+7e-16]; prediction 0 for all lambda on constant branch')
for row in scales: print(row)
for row in hawking: print(row)
