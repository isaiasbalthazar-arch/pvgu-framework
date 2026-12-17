import os, json, pathlib, numpy as np, pandas as pd
import matplotlib
matplotlib.use('Agg')
p=pathlib.Path('/mnt/data')
out=p/'memoria01'
os.chdir(out)
nb=json.loads((p/'TTT_main.ipynb').read_text())
for i in [1,3,5,7,9,11,14]:
    print("cell",i,flush=True)
    src=''.join(nb['cells'][i]['source'])
    if i==3: src=src.replace("DATA_DIR = Path('.')","DATA_DIR = Path('/mnt/data')")
    exec(compile(src,f'cell_{i}','exec'))
sigma_summary.to_csv(out/'original.csv',index=False)
np.savez(out/'original.npz',r=r,sr=sr,srmass=srmass,idx_opt=idx_opt,idx_opt_fixed=idx_opt_fixed,massmean=massmean,r_q_bin=r_q_bin,maxmu=maxmu,maxmu_fixed=maxmu_fixed,mean_null_fiducial=mean_null_fiducial,sigma_null_fiducial=sigma_null_fiducial,mean_null_fixed=mean_null_fixed,sigma_null_fixed=sigma_null_fixed,mean_null_reoptimized=mean_null_reoptimized,sigma_null_reoptimized=sigma_null_reoptimized)
