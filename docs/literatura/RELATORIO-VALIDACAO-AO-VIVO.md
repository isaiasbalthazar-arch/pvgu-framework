# Literature Intelligence ALPHA v0.2 — validação ao vivo (15/12/2026)

Aquisição controlada arXiv serial, uma conexão por vez, intervalo mínimo de 3 s entre inícios de requisição. Registros brutos preservados sem sobrescrita em `raw/`. Manifesto verificável em `MANIFESTO-FALHAS.json`.

**Limites:** relevância/filas heurísticas não calibradas; sem detecção, sem resultado científico, sem confirmação cruzada entre linhas; nada publicado nem enviado ao GitHub. A fila ALNT foi medida localmente nesta validação (termos de superfície lunar/tecnoassinatura), separada das demais.

- Requisições: 8 (8 sucesso, 0 falha)
- Intervalos entre inícios (s): 3.063, 3.098, 3.099, 3.05, 3.05, 3.051, 3.05
- Intervalo mínimo observado: 3.05 s
- Artigos únicos deduplicados: 40
- Sem classificação: 9
- Em múltiplas filas (compartilháveis): 5
- Verificação de hashes do manifesto: OK

## Desempenho medido das filas

| Fila | Total | Alta | Revisão | Fração dos únicos | Score mín–máx |
|---|---:|---:|---:|---:|---|
| CPC-06 — Spin e persistência geométrica | 13 | 7 | 6 | 32.5% | 2.5–29.0 |
| CPC-04 — Fluxos peculiares | 4 | 1 | 3 | 10.0% | 3.0–28.5 |
| Cosmologia histórica | 8 | 7 | 1 | 20.0% | 4.0–12.0 |
| SETI — Métodos de investigação | 10 | 9 | 1 | 25.0% | 3.5–33.5 |
| ALNT — Superfície lunar | 1 | 1 | 0 | 2.5% | 8–8 |

## Requisições

| Tópico | start | status | entradas | bytes | intervalo anterior (s) |
|---|---:|---:|---:|---:|---:|
| torque_mare | 0 | 200 | 5 | 13698 | None |
| torque_mare | 5 | 200 | 5 | 13386 | 3.063 |
| teia_cosmica | 0 | 200 | 5 | 16604 | 3.098 |
| teia_cosmica | 5 | 200 | 5 | 14203 | 3.099 |
| tensao_hubble | 0 | 200 | 5 | 12601 | 3.05 |
| tensao_hubble | 5 | 200 | 5 | 14296 | 3.05 |
| tecnoassinaturas | 0 | 200 | 5 | 14970 | 3.051 |
| tecnoassinaturas | 5 | 200 | 5 | 14057 | 3.05 |

## Artigos únicos (triagem, revisão humana pendente)

- arXiv:2611.26593v2 — Star-forming disc galaxies align tangentially with the cosmic tidal field — filas: CPC-06 — Spin e persistência geométrica [alta]
- arXiv:2611.17202v1 — Parallel alignment of radio AGN jets and large cosmic web structures in the direction of the Shapley supercluster — filas: sem classificação
- arXiv:2611.34111v1 — Halo spin-axis correlations in IllustrisTNG: Lagrangian-to-Eulerian separation mapping, baryonic effects, and redshift-space distortions — filas: CPC-06 — Spin e persistência geométrica [alta]
- arXiv:2605.23338v1 — Dissecting the Perseus-Pisces supercluster observed with CFHT-MegaCam: Exploring late-type galaxy shape alignments within the local cosmic web — filas: CPC-06 — Spin e persistência geométrica [revisao]
- arXiv:2603.29021v2 — The Evolution of the Spin Alignments of Dark Matter Halos in the Cosmic Web — filas: CPC-06 — Spin e persistência geométrica [alta]
- arXiv:2610.39987v1 — Channelled versus Isotropic Accretion of Galaxy Groups onto Clusters: Kinematics, Spin Alignment, and Assembly Bias — filas: CPC-06 — Spin e persistência geométrica [alta]
- arXiv:2611.10910v1 — Impact of the large scale environment on the baryonic scaling relations of disc galaxies: Insights from the GASP survey — filas: CPC-06 — Spin e persistência geométrica [revisao]
- arXiv:2612.12937v1 — A systematic test of redshift-dependent luminosity evolution in Type Ia supernovae — filas: sem classificação
- arXiv:2612.06011v1 — Cepheid Metallicity in the Leavitt Law (C--MetaLL) survey - XI. Metallicity dependence of period-Wesenheit relations based on Gaia DR4 parallaxes — filas: sem classificação
- arXiv:2612.04947v1 — Diagnosing dark energy in the post-DESI era: From effective dynamics to multi-probe consistency tests — filas: Cosmologia histórica [alta]
- arXiv:2605.05972v1 — A statistical look on kinematic planes of satellite galaxies II: The physics behind their early formation in TNG50 MW/M31-like galaxies — filas: CPC-06 — Spin e persistência geométrica [revisao]
- arXiv:2611.23849v1 — Zippers and Twisters II: The lopsidedness of satellite systems around local massive galaxies emerges from a shifting cosmic web landscape — filas: sem classificação
- arXiv:2606.06198v1 — Hub-Aware Hybrid Search: Accelerating the Locally Aligned Ant Technique — filas: sem classificação
- arXiv:2612.03039v1 — Unexpected angular momentum distributions in nearby disc galaxies — filas: CPC-06 — Spin e persistência geométrica [alta]
- arXiv:2611.03537v1 — Baryonic feedback and intrinsic alignments in profile: a frequentist view of DES Y3 cosmic shear — filas: CPC-06 — Spin e persistência geométrica [revisao]
- arXiv:2610.07467v1 — The Rogue One: A Dark Matter-Dominated Dwarf in the Trail of Dark Matter-Deficient Galaxies — filas: sem classificação
- arXiv:2612.07982v1 — Testing the Limits of Neutrino-Assisted Early Dark Energy — filas: Cosmologia histórica [alta]
- arXiv:2612.02588v1 — Supermassive Black Hole Accretion Rates and Mass Growth During Galaxy Mergers — filas: CPC-06 — Spin e persistência geométrica [revisao]
- arXiv:2611.32552v1 — Resolving the Hubble Tension at $0.1σ$ with Early Dark Energy: Key Role of the Highest-redshift Galaxies from JWST Observations — filas: Cosmologia histórica [alta], CPC-04 — Fluxos peculiares [revisao]
- arXiv:2610.28687v1 — Solar System Surface Technosignatures: Searching for Signs of Artificial Design on Extraterrestrial Terrain — filas: SETI — Métodos de investigação [alta], ALNT — Superfície lunar (fila local de validação) [alta]
- arXiv:2612.15859v1 — Can peculiar flows drive apparent phantom dark energy? — filas: CPC-04 — Fluxos peculiares [alta], Cosmologia histórica [alta]
- arXiv:2611.31943v1 — A Wideband Technosignature Search of 210,191 Nearby Main-sequence Stars with the VLA Sky Survey — filas: SETI — Métodos de investigação [alta]
- arXiv:2611.19294v1 — Initial Conditions Dictate Gas-Stellar Counter-Rotation in Galaxies — filas: CPC-06 — Spin e persistência geométrica [alta]
- arXiv:2612.01554v1 — The First Large-scale Search for Technosignatures in Galaxy Clusters with MeerKAT — filas: SETI — Métodos de investigação [alta]
- arXiv:2611.38373v1 — Energy injection versus scaling symmetry as solutions to the Hubble tension after ACT DR6 and DESI DR2 — filas: Cosmologia histórica [alta], CPC-04 — Fluxos peculiares [revisao]
- arXiv:2612.12670v1 — Alleviating the Hubble tension with new α-attractor early dark energy — filas: Cosmologia histórica [alta], CPC-04 — Fluxos peculiares [revisao]
- arXiv:2612.15398v1 — The Scalar Spectral Index of Standard Model Higgs Inflation — filas: Cosmologia histórica [revisao]
- arXiv:2612.05154v1 — A Multibeam Track-Score Filtering Framework for FAST Narrowband Technosignature Searches toward K2-18 — filas: SETI — Métodos de investigação [alta]
- arXiv:2611.16208v2 — Origin of the angular momentum of filaments in the local Universe — filas: CPC-06 — Spin e persistência geométrica [alta]
- arXiv:2611.27069v1 — Beyond the Peak: Constraining early dark energy with the damping tail — filas: Cosmologia histórica [alta]
- arXiv:2610.29038v2 — Postbiological intelligence, interstellar colonization of cyberspaces and the Fermi Paradox: implications for conventional SETI, Cyber SETI and SETA — filas: SETI — Métodos de investigação [alta]
- arXiv:2612.19266v1 — Deep-learning recovery of the projected shapes of transiting objects from light curves — filas: SETI — Métodos de investigação [revisao]
- arXiv:2611.17376v1 — A Large-Scale Technosignature Survey of the Anti-Solar Point with the Allen Telescope Array: Survey Design and Pilot Results — filas: SETI — Métodos de investigação [alta]
- arXiv:2606.25523v1 — Studying HI and the Cosmic Web in the Era of SKA — filas: sem classificação
- arXiv:2611.41649v1 — Formation and evolution of the Gaia wide binaries — filas: CPC-06 — Spin e persistência geométrica [revisao]
- arXiv:2610.22266v1 — Millimetre/Sub-Millimetre SETI: Expanding the Radio Technosignature Parameter Space with ALMA2040 — filas: SETI — Métodos de investigação [alta]
- arXiv:2611.03691v1 — Power Density as a Universal Biosignature: An Application to the Stellivore Hypothesis — filas: SETI — Métodos de investigação [alta]
- arXiv:2612.02755v1 — The Interstellar Medium in I Zw 18 seen with JWST/MIRI: V. Mapping the Ionization Structure and Source(s) — filas: sem classificação
- arXiv:2611.07060v1 — An analytical framework for atmospheric tides on rocky planets. II. Semidiurnal thermotidal torque — filas: sem classificação
- arXiv:2611.26025v1 — The Ionospheric Cut-off as a Potential Radio Technosignature — filas: SETI — Métodos de investigação [alta]
