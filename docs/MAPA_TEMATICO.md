# Mapa temático do pvgu-framework

Documento de navegação preparado em 13/12/2026. Ele **não reorganiza arquivos**: apenas relaciona a estrutura real atual do repositório com a estrutura temática proposta por Isaías.

Repositório: https://github.com/isaiasbalthazar-arch/pvgu-framework  
Branch consultada: `main`  
Commit público observado: `aeaa8479372ee9ffacda6bf54113edf764102dd9`

## 1. Estrutura real atual

A raiz pública contém 7 pastas e 4 arquivos:

```text
pvgu-framework/
├── README.md
├── LICENSE
├── CITATION.cff
├── .gitignore
├── archive/           5 arquivos
├── data/             34 arquivos
├── docs/             15 arquivos, incluindo docs/refoundation/
├── media/             2 arquivos
├── notebooks/         9 arquivos
├── preregistration/   4 arquivos
└── results/           1 arquivo
```

Total reconciliado: **74 arquivos**.

Contagem por pasta:

| Local atual | Arquivos | Conteúdo principal |
|---|---:|---|
| Raiz | 4 | README, licença, citação e `.gitignore` |
| `archive/` | 5 | Cópias e versões históricas preservadas |
| `data/` | 34 | CSV/XLSX e tabelas de dados |
| `docs/` | 15 | Teoria, notação, organização e manifesto Drive MASTER |
| `media/` | 2 | `PVGU_network_boxplot.png`, `PVGU_network_scatter.png` |
| `notebooks/` | 9 | Notebooks e código movidos no lote 1 |
| `preregistration/` | 4 | CPC-05, compromissos de sementes v1/v2 e verificador |
| `results/` | 1 | `results.json` |
| **Total** | **74** |  |

Nota de reconciliação: após o lote 4, o índice declarava 72 arquivos, mas a conferência da árvore encontrou 71, porque o protocolo CPC-05A congelado ainda estava somente local. O PR #7 acrescentou depois 3 arquivos públicos de compromissos/verificador em `preregistration/`, levando o total reconciliado a 74. O protocolo CPC-05A e o adendo CPC-05A.1 continuam fora do GitHub até revisão e decisão de Isaías.

## 2. Estrutura temática proposta

Esta é a proposta de Isaías e também a estrutura descrita no README. Ela ainda **não** é a árvore física atual:

```text
pvgu-framework/
├── README.md
├── LICENSE
├── core_theory/
│   ├── POSTULATES.md
│   ├── EQUATIONS.md
│   ├── GLOSSARY.md
│   └── PREDICTIONS_CATALOG.md
├── cosmological_tests/
├── astrophysical_tests/
├── gravitational_waves/
├── exploratory/
├── notebooks/
├── data/
├── results/
└── docs/
```

Diferenças imediatas:

- `core_theory/`, `cosmological_tests/`, `astrophysical_tests/`, `gravitational_waves/` e `exploratory/` ainda não existem como pastas físicas.
- `notebooks/`, `data/`, `results/` e `docs/` já existem.
- A estrutura real também possui `archive/`, `media/` e `preregistration/`, que não aparecem na proposta temática resumida e devem ser preservadas por função de arquivo, mídia e pré-registro.
- O README descreve a proposta temática como se fosse a estrutura do repositório; até uma reorganização aprovada, este mapa é a referência para não confundir proposta com estado real.

## 3. Correspondência entre estrutura atual e temas

A correspondência abaixo é de navegação. Um mesmo arquivo pode pertencer cientificamente a mais de um tema; a coluna temática indica o destino conceitual principal, não uma ordem de movimentação.

### 3.1 `core_theory/`

| Arquivo ou grupo atual | Tema correspondente | Situação |
|---|---|---|
| `docs/POSTULATES.md` | `core_theory/POSTULATES.md` | Existe, hoje em `docs/` |
| `docs/EQUATIONS.md` | `core_theory/EQUATIONS.md` | Existe, hoje em `docs/` |
| `docs/POSTULADO` e `docs/EQUAÇÕES` | Fundamentos históricos de `core_theory/` | Existem como documentos históricos, sem renomear |
| `docs/NOTATION.md` | Base terminológica para `core_theory/GLOSSARY.md` | Existe, mas não é ainda um glossário completo |
| Fundamentos teóricos, PNO-ONTI e consolidação epistemológica em `docs/` | `core_theory/` e documentação metodológica | Existem por grupo em `docs/` |
| `core_theory/GLOSSARY.md` | Glossário canônico | **Não existe** |
| `core_theory/PREDICTIONS_CATALOG.md` | Catálogo de previsões falsificáveis | **Não existe** |

### 3.2 `cosmological_tests/`

| Grupo atual | Tema correspondente |
|---|---|
| Notebooks de aceleração cósmica/Pantheon, hipótese PVGU–H5 e princípio PVGU em `notebooks/` | Testes cosmológicos e expansão |
| Dados BOSS DR12, DMIG, EGD, FULL_REBUILD, OBS/TRME, TOPOCLASS, TRME e VOID_RM em `data/` | Estrutura em larga escala, vazios, topologia e testes cosmológicos |
| Tabelas ANOVA, bootstrap, correlação, Kruskal, KS e resumos de rede em `data/` | Estatística de apoio aos testes cosmológicos e astrofísicos |
| `results/results.json` | Registro público de resultados e estados CPC |
| `preregistration/CPC-05-pre-registro-2026-12-12.md` | Protocolo e falsificação do teste cosmológico CPC-05 |
| Compromissos de sementes e verificador em `preregistration/` | Governança confirmatória do CPC-05A.1 |

### 3.3 `astrophysical_tests/`

| Grupo atual | Tema correspondente |
|---|---|
| Notebooks de FRB e constante de estrutura fina/PNO em `notebooks/` | Fenômenos astrofísicos e física fundamental aplicada |
| Documentos sobre Sagittarius A*, Vazio de Boötes, estrutura fina e PNO em `docs/` | Complementaridade buraco negro–vazio e testes astrofísicos |
| Documento sobre esferas da cratera lunar Webb em `docs/` | Tecnoassinaturas, PNO/ONTI e investigação lunar |
| Dados de rede e tabelas estatísticas em `data/` | Apoio quantitativo transversal |
| Imagens de rede em `media/` | Figuras de apoio, sem mudar de pasta por tema |

### 3.4 `gravitational_waves/`

| Arquivo ou grupo atual | Tema correspondente |
|---|---|
| `notebooks/GW190521.ipynb` | Evento GW190521 e excitação/impedância geométrica |
| Documentos e dados associados a GW190521, quando presentes em `docs/` e `data/` | Ondas gravitacionais |
| Resultados CPC relacionados em `results/results.json` | Registro de estado, não substitui o estudo do evento |

### 3.5 `exploratory/`

| Grupo atual | Tema correspondente |
|---|---|
| `archive/` inteiro | Histórico, duplicatas e exploração preservada |
| `archive/PVGU_TRME_v3.csv`, `v4` e `v5` | Versões históricas duplicadas de TRME |
| Cópia de viagem interestelar e cópia Sagittarius/Boötes em `archive/` | Material histórico/exploratório |
| Arquivos sem extensão e documentos de consolidação em `docs/` | Exploração conceitual e histórico, até classificação editorial |
| Notebooks H5 e laboratórios ainda não consolidados em `notebooks/` | Hipóteses exploratórias, sem promover a resultado confirmado |

### 3.6 Pastas que permanecem por função

| Pasta atual | Função permanente |
|---|---|
| `notebooks/` | Código e laboratórios computacionais, mesmo quando o tema é cosmologia, FRB ou ondas gravitacionais |
| `data/` | Dados e tabelas, separados do código que os consome |
| `results/` | Saídas públicas versionadas, incluindo `results.json` |
| `docs/` | Documentação, notação, organização, manifestos e mapa temático |
| `preregistration/` | Protocolos, compromissos criptográficos e verificadores |
| `media/` | Figuras e mídia |
| `archive/` | Preservação histórica sem apagar duplicatas |

## 4. Lacunas temáticas

1. **`GLOSSARY.md` não existe.** `docs/NOTATION.md` cobre a notação aceita, mas ainda não é um glossário científico completo.
2. **`PREDICTIONS_CATALOG.md` não existe.** Há pré-registros e resultados CPC, mas não um catálogo único de previsões com estado, observável, critério de falsificação e prazo.
3. **As cinco pastas temáticas novas não existem fisicamente.** Criá-las vazias só para imitar o README não acrescentaria informação; melhor criá-las quando houver conteúdo aprovado para cada uma.
4. **O README está adiantado em relação à árvore real.** Ele apresenta a estrutura temática proposta e os quatro documentos Tier-0 como camada canônica, embora dois deles ainda não existam e os outros dois estejam em `docs/`.
5. **O protocolo CPC-05A e o adendo CPC-05A.1 ainda não estão no GitHub.** Eles aguardam revisão de Isaías; este mapa não os publica nem altera seus hashes.
6. **Falta um índice temático arquivo a arquivo dentro do repositório.** Este documento é a primeira versão local desse índice, por grupos e arquivos nomeados quando a correspondência é inequívoca.

## 5. Regra de movimentação

Nenhum arquivo deve ser movido, renomeado ou apagado apenas para fazer a árvore coincidir com este mapa.

Qualquer reorganização temática futura deve seguir o padrão já usado:

1. lote pequeno e tematicamente coerente;
2. branch própria;
3. somente renomeações, sem alterar conteúdo;
4. conferência de diff e contagens antes/depois;
5. índice antigo → novo caminho;
6. pull request;
7. revisão pessoal de Isaías antes do merge;
8. preservação de `archive/`, `preregistration/`, resultados e caminhos já citados publicamente, salvo redirecionamento/índice explícito aprovado.

Enquanto isso não acontecer, a estrutura real continua sendo a de `archive/`, `data/`, `docs/`, `media/`, `notebooks/`, `preregistration/` e `results/`, e a estrutura temática funciona como mapa de leitura.
