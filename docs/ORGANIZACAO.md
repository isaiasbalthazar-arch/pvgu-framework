# PVGU — Plano de organização do repositório (dezembro de 2026)

Documento de planejamento criado na branch `organizacao-2026-12`. **Nada foi apagado, movido ou renomeado nesta etapa.** Os 64 arquivos que estavam na raiz da `main` continuam exatamente onde estavam; este arquivo apenas registra o destino proposto de cada um.

## Estrutura final proposta

Raiz enxuta, apenas com:

- `README.md`
- `LICENSE`
- `CITATION.cff`
- `.gitignore`
- `docs/` — documentos, textos e PDFs
- `notebooks/` — notebooks (`.ipynb`) e scripts (`.py`)
- `data/` — dados (`.csv`/`.xlsx`), sempre com proveniência registrada
- `results/` — resultados gerados a partir dos dados
- `media/` — imagens (`.png`)
- `archive/` — duplicatas exatas e cópias, preservadas sem exclusão
- `preregistration/` — pré-registros fechados (ex.: CPC-05)

## Regras da movimentação

- A movimentação será feita em PRs seguintes, **um lote por vez**, cada um com índice antigo → novo para conferência.
- Nenhum arquivo é apagado: duplicatas exatas e arquivos “Cópia de…” vão para `archive/`, não para a lixeira.
- Dados em `data/` só entram com proveniência (origem, data, método de geração).
- Dados brutos pesados e material privado ficam no **Drive MASTER**; neste repositório entram apenas o manifesto e o hash desses itens.
- Textos antigos não são reescritos; equivalências de notação ficam em `docs/NOTATION.md`.

## Índice de destino proposto dos 64 arquivos da raiz

### Permanecem na raiz (2)

- `README.md`
- `LICENSE`

### `notebooks/` — notebooks e scripts (9)

- `CDG_2.ipynb`
- `Constante_de_Estrutura_Fina_e_PNO.ipynb`
- `FRBs.ipynb`
- `GW190521.ipynb`
- `Hipótese_experimental_PVGU–H5.ipynb`
- `NOTEBOOK_PVGU_—_FRB_20121102A.ipynb`
- `Princípio_da_Vibração_Geométrica_Universal_(PGVU).ipynb`
- `hipótese_experimental_pvgu–h5.py`
- `is_cosmic_acceleration_a_physical_energy_or_a_geometric_effect_a_data_driven_test_of_cdm_vs_pvgu_using_pantheonplus_and_desi.ipynb`

### `data/` — dados com proveniência (34)

- `BOSS_DR12_VOID_MAO2017.csv`
- `BOSS_DR12_VOID_MAO2017.xlsx`
- `PVGU_DMIG_v1_results.csv`
- `PVGU_DMIG_v2.csv`
- `PVGU_DMIG_v3_results.csv`
- `PVGU_DMIG_v4_results.csv`
- `PVGU_EGD_candidates.csv`
- `PVGU_EGD_top20.csv`
- `PVGU_FULL_REBUILD_augmented_voids.csv`
- `PVGU_FULL_REBUILD_summary_correlations.csv`
- `PVGU_OBS_2_TRME.csv`
- `PVGU_OBS_2_catalog.csv`
- `PVGU_OBS_3_catalog.csv`
- `PVGU_OBS_3_robust.csv`
- `PVGU_OBS_catalog.csv`
- `PVGU_OBS_void_candidates.csv`
- `PVGU_TOPOCLASS_anova.csv`
- `PVGU_TOPOCLASS_augmented_voids.csv`
- `PVGU_TOPOCLASS_bootstrap.csv`
- `PVGU_TOPOCLASS_summary.csv`
- `PVGU_TOPOCLASS_top50_candidates.csv`
- `PVGU_TOPOCLASS_v3_augmented.csv`
- `PVGU_TOPOCLASS_v3_partial_correlations.csv`
- `PVGU_TRME_v1.csv`
- `PVGU_TRME_v2.csv`
- `PVGU_TRME_v6.csv`
- `PVGU_VOID_RM_core_metrics.csv`
- `PVGU_VOID_RM_radial_raw.csv`
- `anova.csv`
- `bootstrap_results.csv`
- `correlation.csv`
- `kruskal.csv`
- `ks_test.csv`
- `network_class_summary.csv`

### `docs/` — documentos, PDFs e textos sem extensão (12)

- `Consolidação epistemológica - PVGU_`
- `Constante de Estrutura Fina e PNO - Colab.pdf`
- `EQUATIONS.md`
- `EQUAÇÕES`
- `Esferas cratera lunar Webb_`
- `FUNDAMENTO TEÓRICOS - PVGU.pdf`
- `Hipótese experimental PVGU–H5`
- `PNO-ONTI.pdf`
- `POSTULADO`
- `POSTULATES.md`
- `Sagittarius A_ vs Boötes Void Teste de Complementaridade Vibracional Geométrica - Colab(1).pdf`
- `Vazio de Boots - Colab.pdf`

### `media/` — imagens (2)

- `PVGU_network_boxplot.png`
- `PVGU_network_scatter.png`

### `archive/` — duplicatas exatas e cópias, sem exclusão (5)

- `Cópia de Viagem interestelar_`
- `Cópia_de_Sagittarius_A_vs_Boötes_Void_Teste_de_Complementaridade_Vibracional_Geométrica.ipynb`
- `PVGU_TRME_v3.csv`
- `PVGU_TRME_v4.csv`
- `PVGU_TRME_v5.csv`

Total conferido: 2 + 9 + 34 + 12 + 2 + 5 = **64 arquivos**.

## Próximos passos

1. Revisão e merge deste PR pelo autor.
2. PRs de movimentação, um lote por vez (notebooks, dados, documentos, mídia, arquivo), cada um com índice antigo → novo.
3. Manifesto com hashes do material que permanece no Drive MASTER.
