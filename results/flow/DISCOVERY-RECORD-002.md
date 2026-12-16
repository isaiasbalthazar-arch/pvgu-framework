# PVGU-SRE — DISCOVERY RECORD 002

- **Experimento:** FLOW-02 — autocorreção e confrontação cosmológica.
- **Natureza:** investigação observacional exploratória, reprodução adversarial do FLOW-01.
- **Fonte:** Cosmicflows-4 (38.057 grupos).
- **Resultado:** coordenadas corrigidas (RA em graus), cascas radiais não sobrepostas com amplitudes 41,5–340,7 km/s, direção moderadamente estável até ~150 Mpc, amplitude fortemente dependente de estimador/coluna/ponderação.
- **Confrontação física:** mocks ΛCDM espacialmente correlacionados, p = 0,50–1,00; nenhum excesso perante o modelo convencional nos cenários testados. Rejeitar nulo de embaralhamento não implica rejeitar ΛCDM.
- **Evidência de nova física:** não estabelecida.
- **Estado:** exploratório compatível com ΛCDM; artigo somente em rascunho; reprodução independente pendente.
- **Registro formalizado em:** 15/12/2026, por determinação de Isaías Balthazar da Silva.

## Relação com o DISCOVERY RECORD 001

O Record 001 (FLOW-01) fica **preservado como histórico invalidado**, com errata crítica: RA em graus tratado como horas (`deg2rad(RA*15)`). Amplitudes, direções e p-valores originais não são válidos. Invalidação rastreável em `invalidations.json` (SDE-AC-05, hash-chain verificada).

## Proteções permanentes derivadas

SDE-AC-01..05 e SRE-AC-01..02 implementadas em `pvgu-sre-operacional/integrations/sde_protections.py`, ligadas ao healthcheck (`sde_protections`) e ao comando `operations.py protections`, com testes em `tests_ops/test_sde_protections.py`. Ver `RELATORIO-PROTECOES-SDE-SRE.md`.

Não construímos uma máquina para confirmar o PVGU; construímos um laboratório para investigar se o PVGU tem razão para existir como alternativa física. Que a natureza tenha sempre a última palavra.
