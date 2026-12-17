# Metadados unificados — Drive MASTER (PRs #11–#23)

Regeneração dos arquivos de metadados da raiz após os merges sequenciais dos PRs #13–#23, cujos conflitos foram resolvidos por união dos dois lados. **Não mesclar sem aval explícito de Isaías.** Nenhum arquivo de conteúdo é alterado por este pacote: só os 6 metadados da raiz.

- Arquivos de conteúdo únicos catalogados: **638** (178740382 bytes), hashes SHA-256 conferidos contra os pacotes locais originais.
- Itens só por manifesto/hash: **128** únicos (ver EXCLUIDOS-MANIFESTO.csv).
- Varredura de segredos/custódia/IDs privados: 0 achados reais; 5 falsos positivos de código matricial e 13 excluídos por varredura, todos registrados em VARREDURA-SEGREDOS.json e presentes em EXCLUIDOS-MANIFESTO.csv.
- Gate confirmatório BLOCKED, 0 caixas.

## Pacotes reunidos

| PR | Título | Conteúdo novo | Excluídos no pacote |
|---|---|---:|---:|
| #11 | CPC-05A congelado + módulos fiéis Drive MASTER (27, 30, 34–39, 43, 45) | 109 | 13 |
| #12 | Módulos grandes fiéis Drive MASTER (31–33, 40, 41, 44, 46A) | 65 | 24 |
| #13 | Setores fiéis Drive MASTER 09–10 parte A (FOUNDATION, CORE II) | 23 | 0 |
| #14 | Setores fiéis Drive MASTER 09–10 parte B (FOUNDATION, CORE II) | 21 | 1 |
| #15 | Setores fiéis Drive MASTER 11–13 (GENESIS, THERMO, REALITY) | 10 | 0 |
| #16 | Histórico fiel Drive MASTER 01–03 parte A | 20 | 4 |
| #17 | Histórico fiel Drive MASTER 01–03 parte B | 17 | 2 |
| #18 | Histórico fiel Drive MASTER 04 parte A — Bullet Cluster e harmônicos | 15 | 2 |
| #19 | Histórico fiel Drive MASTER 04 parte B — Bullet Cluster e harmônicos | 20 | 1 |
| #20 | Histórico fiel Drive MASTER 04 parte C — Bullet Cluster e harmônicos | 14 | 2 |
| #21 | Histórico fiel Drive MASTER 05–08 | 36 | 6 |
| #22 | REFOUNDATION restante Drive MASTER (00–26, 28, 29, 42A/B) | 253 | 48 |
| #23 | Dados observacionais MASTER — manifesto, proveniência e hashes | 35 | 26 |

## Correções desta regeneração

- entrada duplicada removida do manifesto: drive-master/03 — Buracos negros, vazios e ondas gravitacionais/Vazio de Boots - Colab__dup2.pdf (PR #17, mesmo hash)
- tamanho corrigido: drive-master/14 — REFOUNDATION/42A — CPC-04F.4 — Seleção e resíduos espaciais/audit.json 142 -> 0 (PR #22; hash SHA-256 confere)
- linha duplicada removida dos excluídos: 03 — Buracos negros, vazios e ondas gravitacionais/Sagittarius A_ vs Boötes Void Teste de Complementaridade Vibracional Geométrica - Colab.pdf (PR #16)
- Esquemas de EXCLUIDOS-MANIFESTO.csv unificados (path_master, size, hash, hash_tipo, motivo, pr_origem); hashes MD5 do Drive e SHA-256 preservados com o tipo nomeado, sem conversão.
- Entradas de metadados dos pacotes individuais (PR-BODY, README-INDICE etc.) saem do manifesto de conteúdo; SHA256SUMS.txt passa a listar o conteúdo catalogado e os 5 metadados regenerados (exceto ele próprio).
