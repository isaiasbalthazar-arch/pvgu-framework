Metadados unificados Drive MASTER (PRs #11–#23) — regeneração pós-merge

Regenera os 6 arquivos de metadados da raiz (MANIFESTO-PACOTE.csv, EXCLUIDOS-MANIFESTO.csv, VARREDURA-SEGREDOS.json, README-INDICE.md, PR-BODY.md, SHA256SUMS.txt), substituindo as versões unidas manualmente nos merges dos PRs #14–#23, que podiam conter entradas duplicadas e hashes de metadados desatualizados.

- 638 arquivos de conteúdo únicos catalogados com SHA-256 conferido contra os pacotes originais; nenhum arquivo de conteúdo alterado.
- 128 itens só por manifesto/hash, esquema unificado com tipo do hash nomeado.
- Correções: entrada duplicada removida do manifesto: drive-master/03 — Buracos negros, vazios e ondas gravitacionais/Vazio de Boots - Colab__dup2.pdf (PR #17, mesmo hash); tamanho corrigido: drive-master/14 — REFOUNDATION/42A — CPC-04F.4 — Seleção e resíduos espaciais/audit.json 142 -> 0 (PR #22; hash SHA-256 confere); linha duplicada removida dos excluídos: 03 — Buracos negros, vazios e ondas gravitacionais/Sagittarius A_ vs Boötes Void Teste de Complementaridade Vibracional Geométrica - Colab.pdf (PR #16).
- Varredura reunida: 0 achados reais, 5 falsos positivos matriciais, 13 excluídos por varredura registrados.
- Gate confirmatório BLOCKED, 0 caixas. Não mesclar sem aval explícito de Isaías.
