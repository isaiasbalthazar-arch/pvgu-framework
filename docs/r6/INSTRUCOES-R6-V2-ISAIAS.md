# R6 v2 — passo a passo para Isaías (só após aprovar o adaptador SIG)
Pré-condições: R5 aprovado; adaptador em ADAPTADOR-SIG-R6.md aprovado por você.
Nenhuma semente real foi gerada na preparação/testes (só descartáveis).
1. Baixe `gerar_compromissos_r6_v2.py` e `verificar_compromissos_r6_v2.py`.
2. Simule: `python3 gerar_compromissos_r6_v2.py` (descartável, nada gravado).
3. Escolha local privado FORA de GitHub, Drive e desenvolvimento (pendrive/cofre).
   Custódia e público devem ser arquivos novos e distintos (sem sobrescrita/alias).
4. Gere as reais uma única vez:
   `python3 gerar_compromissos_r6_v2.py --confirmar --adaptador-sig-aprovado --custodia /caminho/privado/CUSTODIA_R6_NAO_PUBLICAR.json --publico compromissos-publicos-r6.json`
5. Verifique: `python3 verificar_compromissos_r6_v2.py /caminho/privado/CUSTODIA_R6_NAO_PUBLICAR.json compromissos-publicos-r6.json`
   → S01–S04 OK. Se o público falhar após a custódia, NÃO gere de novo: derive com
   `--emitir-publico` a partir da custódia preservada.
6. Backup da custódia em segundo local privado. Nunca envie a custódia.
7. Envie a Starchild SOMENTE `compromissos-publicos-r6.json`.
8. S01 validação fora da alegação; S02–S04 confirmatórias. Só então R7 autoriza S01.
