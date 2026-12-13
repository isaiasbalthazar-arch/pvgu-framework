# Manifesto de sincronização — Drive MASTER → GitHub (prioridade 1)

Data do inventário: 13 de dezembro de 2026.

## Proveniência

- Fonte: Google Drive, pasta “PVGU — REPOSITÓRIO CIENTÍFICO MASTER”, subpasta “14 — REFOUNDATION”.
- Destino proposto: `docs/refoundation/` neste repositório, em branch/PR próprios, sem merge sem revisão do Isaías.
- Este manifesto registra inventário e proveniência. O conteúdo fiel dos pacotes entrará depois, com arquivos concedidos para upload, após varredura de segredos e conferência de hash.

## Regras de sincronização

- Nada de dados brutos pesados, backups, diário pessoal, credenciais, tokens, `.env` ou material privado no GitHub público; nesses casos, somente manifesto, proveniência e hash.
- Arquivos grandes ou binários pesados (incluindo `.zip`): registrar neste manifesto em vez de enviar.
- Varredura de segredos antes de qualquer commit de conteúdo.
- Nada é apagado no Drive nem no GitHub nesta etapa.

## Prioridade 1 — inventário

### 27 — Mathematical Core 1.0 (modificado em 11 de dez.)

| Arquivo no Drive | Tamanho | Destino |
| --- | --- | --- |
| `Mathematical_Core_1.0.md` | 7 KB | conteúdo (pendente de concessão) |
| `verify_core.py` | 1 KB | conteúdo (pendente de concessão) |
| `checks.csv` | 414 bytes | conteúdo (pendente de concessão) |
| `manifest.csv` | 362 bytes | conteúdo (pendente de concessão) |
| `diario.md` | 352 bytes | somente manifesto |
| `27_Mathematical_Core_1.0.zip` | 6 KB | somente manifesto (binário) |

### Marcos CPC 30–42B (pastas no Drive, modificadas em 11–12 de dez.)

- 30 — CPC 1.1 (Auditoria + Adendo)
- 31 — CPC 1.2 (Geometria e Curvatura)
- 32 — CPC 1.3 (Operador de Persistência)
- 33 — CPC 1.4 (Horizonte)
- 34 — CPC 1.5 (Holografia)
- 35 — CPC 1.6 (Unificação + R)
- 36 — CPC 1.7 (Cosmologia — H(z))
- 37 — CPC 1.8 (Setor Escalar)
- 38 — CPC 1.9 (Matéria Escura)
- 39 — CPC 1.10 (Vácuo)
- 40 — CPC 2.0 (Consolidação)
- 41 — CPC 2.1 (Equações)
- 42 — CPC 2.2 (Fechamento Teórico)
- 42B — CPC 2.3 (Auditoria Final)

Conteúdo de cada marco: pendente de concessão para upload fiel, com varredura de segredos e hash antes do commit. Diários, backups e binários de cada pacote ficam somente neste manifesto.

### Marcos 43–45

- 43 — CPC 3.0 (Expansão Científica)
- 44 — CPC 3.1 (Consolidação)
- 45 — CPC 3.2 (Expansão)

Conteúdo: pendente de concessão, nas mesmas regras acima.

### results.json

- Já presente neste repositório em `results/results.json`; nenhuma ação necessária nesta etapa.

### 46A — PVGU Studio — Blogger Edition (modificado em 11 de dez.)

| Arquivo no Drive | Tamanho | Destino |
| --- | --- | --- |
| `README.md` | 4 KB | conteúdo (pendente de concessão) |
| `manifest.csv` | 1 KB | conteúdo (pendente de concessão) |
| `PVGU_Studio_Blogger.txt` | 37 KB | conteúdo (pendente de concessão e de varredura) |
| `PVGU_Studio_Previa.html` | 38 KB | conteúdo (pendente de concessão e de varredura) |
| `tests.log` | 183 bytes | somente manifesto (log) |
| `PVGU_Studio_Blogger_v0.1.0.zip` | 1,2 MB | somente manifesto (binário) |

## Estrutura proposta em docs/refoundation/

```text
docs/refoundation/
  MANIFESTO_SYNC_DRIVE_MASTER.md
  27-mathematical-core-1.0/
  30-cpc-1.1/ … 42b-cpc-2.3/
  43-cpc-3.0/  44-cpc-3.1/  45-cpc-3.2/
  46a-pvgu-studio/
```

## Pendências

1. Concessão dos arquivos da prioridade 1 para upload fiel.
2. Varredura de segredos e cálculo de hash (SHA-256) de cada arquivo antes do commit de conteúdo; registrar os hashes neste manifesto.
3. Revisão do Isaías antes de qualquer merge.
