# PVGU-SRE — DISCOVERY RECORD 001

- **Experimento:** FLOW-01, aprofundado por FLOW-02.
- **Natureza:** investigação observacional exploratória.
- **Fonte:** Cosmicflows-4, tabela de grupos `kcf4allvel` (38.057 registros).
- **Resultado originalmente registrado:** coerência cinemática local perante nulo de embaralhamento (85,8 km/s em D<50 Mpc; 65,0 km/s em D<100 Mpc; 14,6 km/s em 100–200 Mpc).
- **Compatibilidade física:** convencional.
- **Evidência de nova física:** não estabelecida.
- **Estado:** candidato à reprodução independente.
- **Registro formalizado em:** 15/12/2026, por determinação de Isaías Balthazar da Silva.

## ERRATA IMEDIATA (integridade, 15/12/2026)

Na reprodução para o FLOW-02 foi detectado erro de unidade no FLOW-01: a coluna RA está em **graus** (metadados `unit=deg`, intervalo 0,0023–359,9976), mas o código calculou `deg2rad(RA*15)`, tratando RA como horas. Portanto amplitudes, direções e p-valores originalmente reportados **não são válidos** e ficam preservados apenas como histórico. O marco permanece: o laboratório produziu, auditou e corrigiu um resultado com dados reais sem forçar interpretação favorável. Os números corrigidos estão no relatório FLOW-02.

Classificação preservada: sinal exploratório de coerência cinemática, compatibilidade convencional, nenhuma evidência PVGU estabelecida, artigo somente em rascunho até reprodução independente e documentação completa.
