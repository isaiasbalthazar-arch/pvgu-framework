# Mapa temático do pvgu-framework — navegação atual (19/12/2026)

Documento de navegação. **Não reorganiza arquivos**: nenhum arquivo é movido, renomeado ou apagado por este mapa. Substitui como referência atual o mapa de 13/12/2026 (74 arquivos), preservado como registro histórico.

Repositório: https://github.com/isaiasbalthazar-arch/pvgu-framework · Branch `main` · Commit de referência `49646e7ed1b36d92a9e024bef97c36d7fb361cf9`.

## Estrutura real atual — 9 diretórios

| Diretório | Função |
|---|---|
| `archive/` | Histórico e versões anteriores preservadas |
| `data/` | Dados e tabelas |
| `docs/` | Fundamentos, literatura, notação, mapa, padrão editorial |
| `drive-master/` | Espelho temático fiel do Drive MASTER (15 setores) com metadados/proveniência |
| `media/` | Figuras e materiais visuais |
| `notebooks/` | Laboratórios computacionais |
| `preregistration/` | Protocolos e compromissos públicos (CPC-05/05A/05A.1, R6) |
| `results/` | Registro público de resultados (`results.json`) |
| `sig-cientifico/` | Governança científica SIG/R7 (gate BLOCKED, 0 caixas) |

Raiz: README, LICENSE, CITATION.cff, .gitignore, .zenodo.json, README-INDICE.md, MANIFESTO-PACOTE.csv, EXCLUIDOS-MANIFESTO.csv, SHA256SUMS.txt, VARREDURA-SEGREDOS.json, PR-BODY.md.

Manifesto de conteúdo (README-INDICE): 638 arquivos únicos catalogados (178.740.382 bytes), 128 itens só por manifesto/hash, varredura de segredos com 0 achados reais. Escopo do manifesto ≠ contagem recursiva total da árvore.

## Camada Tier-0 — estado real

| Documento | Estado |
|---|---|
| `docs/POSTULATES.md` | Existe (formulação jun/2026, histórica) |
| `docs/EQUATIONS.md` | Existe (v1.0 jun/2026; ver errata Tier 0) |
| `GLOSSARY.md` | **Não existe** — `docs/NOTATION.md` cobre notação, não glossário completo |
| `PREDICTIONS_CATALOG.md` | **Não existe** — há pré-registros e CPCs, sem catálogo único de previsões |

O README lista os quatro como camada canônica; até existirem, esta tabela é a referência para não confundir proposta com estado real.

## Regra de movimentação (preservada)

Nenhum arquivo se move só para coincidir com o mapa. Reorganização futura: lote pequeno, branch própria, só renomeações, diff/contagens conferidos, índice antigo→novo, PR, revisão pessoal de Isaías antes do merge, preservação de `archive/`, `preregistration/`, resultados e caminhos citados.
