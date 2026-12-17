# PVGU — REFOUNDATION R0.18 / E18B
## Local and nonlocal gravitational tidal response
Data: BORG SDSS posterior-mean density, T-web KL and three constrained void catalogs. 2026-12-08.

### Method
Gaussian smooth the full zero-mean density on the periodic 256³ cube (750 Mpc/h); suppress Nyquist planes as in E18. At nearest voxel center to each selected root void center, split the smoothed density contrast into a sphere of radius L and its complement. The discrete operator is S_ij = IFFT[(k_i k_j/k² - delta_ij/3) FFT(delta)], with zero DC and Nyquist planes. Calculate S_int by summing the inverse Fourier kernel over source voxels within L; S_ext=S_total-S_int. This defines a scale- and boundary-dependent spatial attribution, not a causal propagation mechanism. Uniform contrast background and isotropic spherical sources have no trace-free contribution at a symmetric center. The decomposition applies to the smoothed field, not the unsmoothed original distribution.
Q=1.5 tr(S²); Q=Q_int+Q_ext+3 tr(S_int S_ext). Ratio of sums is an intensity-weighted descriptive statistic, not a fraction of mass or a probability. The cross term can have either sign. 
Selection: catalog 1,2,3; root parent=-1 and level=0, Rv>=20 Mpc/h; cube margin >2Rv+24; KL evaluated by interpolation at original center >=0.1 or 0.5 bit. L/Rv=0.5,1,2; Gaussian R=8,16 Mpc/h. Centers snapped to nearest voxel (median 1.4001, max 2.3683 Mpc/h). Selection yields 388 records (136,122,130) with KL>=0.1; 112 (42,33,37) with KL>=0.5. Not independent observations.
Input SHA-256 matches R0.17 for density, T-web and voids. Velocity not required or processed.
### Results
For KL>=0.5, ranges across catalogs of sum Q_ext/sum Q_total:
L/Rv | R=8 | R=16
0.5 | 0.6755–0.7226 | 0.8759–0.8847
1 | 0.3305–0.3918 | 0.6296–0.6430
2 | 0.0911–0.1157 | 0.2613–0.2796
At L=Rv cross term / total is 0.2754–0.2993 (R8) and 0.2732–0.2805 (R16). Q_ext exceeds Q_int for all 112 selected records at R16, L=Rv; R8 fractions 0.5476–0.6970.
For KL>=0.1, external ratio at L/Rv=1 is 0.3441–0.3498 (R8) and 0.5992–0.6325 (R16). The qualitative result is robust to these two KL cuts. It is sensitive to smoothing and radius.
### Numerical checks
R8, R16 respectively: mean Q = 0.03304770216, 0.01028824877; var smoothed delta = 0.03304770216, 0.01028824784. Maximum tensor trace (total) 7.46e-8 and 3.17e-8, maximum Q decomposition absolute error 9.72e-17 and 3.13e-17 (algebraic closure is by construction). At first selected center, explicit direct convolution full and outside sphere at L=Rv agree with FFT and subtraction to absolute error <=2.46e-8 across components/scales. Uniform sphere tensor check <=1.75e-8 for one radius. Initial code corrected indexing of offsets beyond each center's maximum radius and conversion of uniform-sphere check to NumPy abs; no results published from failed attempts.
### Assessment
Positive: quantitative scale-dependent internal/external decomposition; cross term non-negligible; independent direct-kernel implementation check at one center, plus homogeneous sphere check.
Negative: no evidence of an additional vacuum property; cannot interpret exterior intensity as independent energy contribution or universal fixed share.
Inconclusive: specificity to voids (no matched controls in this stage), effects of posterior averaging, repeated/shared catalogs, coordinate and snapping uncertainty, cut/smoothing dependence, periodic boundaries and missing large-scale modes. Splitting smoothed density permits leakage across L; a raw-source split followed by smoothing is a different analysis. No significance tests or claims of independent realizations.
Next: compare matched non-void controls under same estimator; repeat with split before smoothing and sensitivity to subvoxel location, survey coverage and kernel boundaries. 
### Reproduction
python e18b.py /path/to/original_archives /path/to/output
Requires Python, NumPy, SciPy and e18_pilot.py (included). CSVs contain all individual records and aggregated summaries, plus check tables for each scale. 
