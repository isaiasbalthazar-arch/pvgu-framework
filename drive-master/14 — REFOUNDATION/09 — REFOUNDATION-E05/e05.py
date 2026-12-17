"""E05: Weyl at leading scalar order, synthetic FFT identity, published DES/Planck summary, DESI BAO stiff profile. No raw maps or lambda_W inference."""
from pathlib import Path
import csv
import numpy as np
from scipy.optimize import minimize_scalar,brentq
from scipy.special import roots_legendre
from scipy.linalg import block_diag
P=Path(__file__).resolve().parent
# For scalar modes and negligible slip, T_ij=(k_i k_j/k² - delta_ij/3)*delta(k), E_ij/H0²=(3/2)Om*T_ij at a=1.
# Synthetic periodic density, no cosmological power spectrum claim.
rng=np.random.default_rng(20261207); n=64; om=.315
x=rng.normal(size=(n,n,n)); k=np.fft.fftfreq(n)*n
# remove Nyquist modes for exact real derivative convention
ks=np.meshgrid(k,k,k,indexing='ij',sparse=True); k2=sum(t*t for t in ks)
X=np.fft.fftn(x); X*=np.exp(-k2/(2*6**2)); X[(k2==0)|((abs(ks[0])==n/2)|(abs(ks[1])==n/2)|(abs(ks[2])==n/2))]=0
x=np.fft.ifftn(X).real; X*=.2/x.std(); x=np.fft.ifftn(X).real
k2safe=np.where(k2==0,1,k2); Esq=np.zeros_like(x)
for i in range(3):
 for j in range(3):
  Tij=ks[i]*ks[j]/k2safe-(i==j)/3
  E=np.fft.ifftn(1.5*om*Tij*X).real; Esq+=E**2
num=8*Esq.mean(); analytic=12*om**2*x.var(); print('FFT:',num,analytic,'relerr',abs(num/analytic-1))
# Model dependent published constraints; central values only (no joint posterior).
anchors=[('Planck 2018',.315,.811,.811*np.sqrt(.315/.3)),('DES Y3',.339,.776*np.sqrt(.3/.339),.776)]
with (P/'weyl_anchors.csv').open('w',newline='') as f:
 w=csv.writer(f); w.writerow(['source','Omega_m','sigma8','S8','W_of_smoothed_E_over_H0^4','rms_E_over_H0^2'])
 for name,o,s,S in anchors:
  W=12*o**2*s**2; w.writerow([name,o,s,S,W,np.sqrt(W/8)]); print(name,o,s,S,W,np.sqrt(W/8))
# Planck H0 dimensional conversion; compare with Schwarzschild horizon, 10 solar mass.
H0c=67.4/299792.458/3.085677581491367e22 # m^-1
rs=2*6.67430e-11*10*1.98847e30/299792458**2
Wcos=12*.315**2*.811**2*H0c**4; Wbh=12/rs**4
print('Wcos m^-4',Wcos,'Wbh m^-4',Wbh,'ratio',Wcos/Wbh,'Fminus1 for eps=.1',.1*Wcos/Wbh)
# Flat FLRW canonical homogeneous scalar kinetic component: rho_X scales a^-6.
rows=list(csv.DictReader((P/'desi_dr2_table4.csv').open())); y=[]; blocks=[]
for r in rows:
 y.append(float(r['DM_or_DV_over_rd'])); s=float(r['sigma'])
 if r['DH_over_rd']:
  y.append(float(r['DH_over_rd'])); t=float(r['sigma_DH']); rho=float(r['rho']);blocks.append([[s*s,rho*s*t],[rho*s*t,t*t]])
 else: blocks.append([[s*s]])
y=np.array(y); C=block_diag(*blocks); inv=np.linalg.inv(C); z=np.array([float(r['z']) for r in rows]); g,w=roots_legendre(64); zs=z[:,None]*(g+1)/2
# B=c/(H0 rd) linear normalization profiled analytically; B>0 for these data.
def predict_shape(om,ox):
 def e(z): return np.sqrt(1+om*((1+z)**3-1)+ox*((1+z)**6-1))
 dm=z/2*((1/e(zs))@w); dh=1/e(z); return np.array([(z[0]*dm[0]**2*dh[0])**(1/3)]+[v for j in range(1,len(z)) for v in (dm[j],dh[j])])
def prof_at(om,ox):
 t=predict_shape(om,ox); B=t@inv@y/(t@inv@t); d=y-B*t; return float(d@inv@d),B

def prof(ox):
 opt=minimize_scalar(lambda om:prof_at(om,ox)[0],bounds=(0,1-ox),method='bounded',options={'xatol':1e-13}); chi,B=prof_at(opt.x,ox);return chi,opt.x,B
opt=minimize_scalar(lambda ox:prof(ox)[0],bounds=(0,.1),method='bounded',options={'xatol':1e-14}); oxbest=min([0,opt.x],key=lambda q:prof(q)[0]); best=prof(oxbest); null=prof(0); limit=brentq(lambda q:prof(q)[0]-best[0]-2.705543,.0,.1,xtol=1e-13)
print('BAO null:',null,'best ox',oxbest,'best',best,'limit dchi2=2.705543',limit,'profile at limit',prof(limit))
with (P/'bao_stiff_profile.csv').open('w',newline='') as f:
 wr=csv.writer(f);wr.writerow(['Omega_X0','chi2_profile','Omega_m_profile','B_profile','delta_chi2_vs_min']);
 for ox in sorted(set(np.r_[np.linspace(0,.015,151),oxbest,limit])):
  chi,o,b=prof(ox);wr.writerow([ox,chi,o,b,chi-best[0]])
for ox in [0,.0001,.0003,.001,.002,.003,.005,.01,limit]: print('profile',ox,prof(ox)[0]-best[0])
