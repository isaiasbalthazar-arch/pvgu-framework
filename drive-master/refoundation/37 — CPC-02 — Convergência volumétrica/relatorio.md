# PVGU — REFOUNDATION | Marco 37 — CPC-02
Referência: 09/12/2026 (Brasil). Investigador: Isaías Balthazar da Silva.
## Proveniência
Recuperados os ZIPs dos marcos 35 e 36, CRC OK e respectivamente 15 e 23 entradas SHA-256 conferidas. A cópia avulsa local dos resultados do Marco36 estava incompleta; usou-se exclusivamente o ZIP integral validado. Protocolo congelado antes das novas evoluções. Sem alterações das funções de dinâmica, diagnóstico ou normalização do Marco36. run37.py reutiliza suas dependências e redireciona a saída. Foram executadas três evoluções novas: L600 semente 20261231, L400 e L600 semente 20261232. As demais três evoluções L400/L600 são recuperadas do Marco36; não são novas réplicas. Os dois processos concluíram com saída 0. Modelos PM convencionais sintéticos, não observações.
## Método e decisão prévia
Comparar L400/N128 e L600/N192, dx=3.125 Mpc/h, 48 passos nominais (50 efetivos), condições Zel'dovich z49, evolução até z0, mesma normalização de ensemble, R8/R16. Modos físicos comuns acoplados via campo L200/N64, demais independentes; não são subvolumes encaixados. Diagnóstico na malha de força, 262144 IDs amostrados uniformemente por realização, quartis por densidade inicial redefinidos em cada configuração. Limites: |delta M_L| relativo <=1%, |delta sigma| relativo <=5%, max |delta quartil| <=0.02. Todos os pares devem passar, além de médias e verificações matemáticas, para encerramento operacional. Não há teste formal de equivalência ou convergência assintótica.
## Resultados
| Semente | R | delta M_L % com sinal | delta sigma % com sinal | max delta quartil | Triagem |
|---|---:|---:|---:|---:|---|
| 20261230 | 8 | -0.175343 | 0.150662 | 0.005722 | PASS |
| 20261231 | 8 | 0.519809 | -1.445556 | 0.008607 | PASS |
| 20261232 | 8 | -0.376842 | 1.243990 | 0.004398 | PASS |
| media | 8 | -0.011973 | -0.026134 | 0.000771 | PASS |
| 20261230 | 16 | 0.145105 | 0.954153 | 0.002932 | PASS |
| 20261231 | 16 | 0.197511 | -2.701293 | 0.001916 | PASS |
| 20261232 | 16 | -0.090342 | 0.727109 | 0.003889 | PASS |
| media | 16 | 0.083931 | -0.358995 | 0.001517 | PASS |

18/18 critérios individuais e 6/6 critérios das médias satisfeitos, não independentes.
R8: média M_L 0.875649778 → 0.875544938; sigma 0.418960461 → 0.418850970.
R16: média M_L 0.952591260 → 0.953390779; sigma 0.208328182 → 0.207580294.

## Dispersão entre sementes (descritiva)
R8 signed_delta_M_pct: média -0.010792; desvio padrão amostral 0.470429; min -0.376842; max 0.519809; n=3.
R8 signed_delta_sigma_pct: média -0.016968; desvio padrão amostral 1.352586; min -1.445556; max 1.243990; n=3.
R8 max_delta_quartile: média 0.006242; desvio padrão amostral 0.002152; min 0.004398; max 0.008607; n=3.
R16 signed_delta_M_pct: média 0.084091; desvio padrão amostral 0.153319; min -0.090342; max 0.197511; n=3.
R16 signed_delta_sigma_pct: média -0.340010; desvio padrão amostral 2.048080; min -2.701293; max 0.954153; n=3.
R16 max_delta_quartile: média 0.002912; desvio padrão amostral 0.000986; min 0.001916; max 0.003889; n=3.

## Controles
Massa máx. 6.191232e-10; MC16 máx. 1.336897e-09; Parseval relativo máx. 3.553996e-08; M_L inicial 1.0–1.0.

## Veredicto
Positivo: 3 pares passaram individualmente em ambas escalas, sem mudar tolerâncias. CPC-02B: replicação L600 concluída. CPC-02C: variância entre três realizações quantificada descritivamente; controle operacional aprovado, covariância cosmológica geral não certificada. CPC-02 encerrado operacionalmente no domínio PM R8/R16, L400/600, dx=3.125, tolerâncias definidas. CPC-01 permanece encerrado operacionalmente em L200 nas condições do Marco36; não extrapolar resolução espacial para todos os volumes. Negativo: as falhas L200/400 do Marco36 permanecem válidas; não usar L200 como caixa certificada para amplitude em R16. Inconclusivo: limite de volume infinito, sementes adicionais, convergência conjunta volume/resolução, dinâmica física fora do PM adotado, outros observáveis, amostragem de partículas e seleção/covariância observacionais. Não se executou L800, pois o critério de triagem predefinido foi satisfeito; reabrir CPC-02 se necessário por alteração do domínio, precisão ou modelo. Não há evidência nova de física adicional. CPC-03–10 inalterados; próximo bloqueio: origem e correspondência espacial BORG–CF4 e validação observacional independente. Nenhum novo teste de CPC-05.
