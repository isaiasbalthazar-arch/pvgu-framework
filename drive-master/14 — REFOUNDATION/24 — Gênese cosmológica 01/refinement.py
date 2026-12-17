from genese01 import *
import pandas as pd
fine=sim(96)
rows=[stats(den,a,'PM_refined',r)[0] for a,den in zip(AZ,fine) for r in [4.,8.]]
pd.DataFrame(rows).to_csv(OUT/'time_refinement.csv',index=False)
print('uniform force',np.max(np.abs(field(grid))))
