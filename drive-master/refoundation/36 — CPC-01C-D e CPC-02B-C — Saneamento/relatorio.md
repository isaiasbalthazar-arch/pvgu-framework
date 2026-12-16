# PVGU — REFOUNDATION | Marco 36 — CPC-01C/D e CPC-02B/C
Referência: 09/12/2026 (Brasil). Investigador: Isaías Balthazar da Silva.
## Proveniência e escopo
Marco 35: todas as 15 entradas de manifesto SHA-256 conferidas. Protocolo escrito antes dos cálculos; extensão L600 registrada separadamente antes de sua execução. Não se alteraram originais, tolerâncias ou cosmologia. PM convencional, transferência aproximada sem bárions explícitos, sem BAO, condições Zel'dovich a=0.02, não observação, não teste de extensão gravitacional. Normalização de ensemble do Marco 35; não renormalizar realizações. O código marco36.py importa cpc0102.py, genese01.py, genese02.py e particle_test.py, cópias inalteradas do Marco 35. Reproduzir em pasta irmã de PVGU_CPC01_02 (manifesto e membros originais necessários), em pasta de saída sem results.csv preexistente: python marco36.py; python linear36.py; python pair36.py; python volume600.py 20261230 (extensão); python summarize36.py. Arquivos de saída contêm 2 escalas por evolução, extremos z49 e z0, não a trajetória completa. Cada diagnóstico usa amostragem uniforme de até 262144 IDs fixos (seed 361) dentro da realização, não mesmos IDs entre cargas diferentes. Quartis redefinidos por densidade inicial; comparações de médias de quartis podem ocultar variabilidade. sigma medido na malha inteira. Não calcular significância a partir dos controles correlacionados.
## Resultados de triagem
Controle | R (Mpc/h) | delta M_L relativo | delta sigma relativo | max delta quartil | resultado conjunto
resolucao_corte_fixo | 8 | 0.376164% | 0.602760% | 0.007918 | PASS
resolucao_corte_fixo | 16 | 0.196731% | 0.332337% | 0.002569 | PASS
novos_modos | 8 | 0.001704% | 0.000615% | 0.000079 | PASS
novos_modos | 16 | 0.000460% | 0.000811% | 0.000010 | PASS
refinamento_completo | 8 | 0.377862% | 0.603379% | 0.007980 | PASS
refinamento_completo | 16 | 0.197190% | 0.333151% | 0.002574 | PASS
refinamento_temporal | 8 | 0.036342% | 0.118711% | 0.000342 | PASS
refinamento_temporal | 16 | 0.013066% | 0.109632% | 0.000155 | PASS
volume_20261230 | 8 | 0.236597% | 3.735768% | 0.003158 | PASS
volume_20261230 | 16 | 0.268268% | 8.232731% | 0.005981 | FAIL
volume_20261231 | 8 | 0.217801% | 0.154235% | 0.015861 | PASS
volume_20261231 | 16 | 0.016578% | 5.648569% | 0.005285 | FAIL
volume_media_pares | 8 | 0.010456% | 1.906763% | 0.007480 | PASS
volume_media_pares | 16 | 0.142601% | 6.912209% | 0.001289 | FAIL
volume400_600_pares | 8 | 0.175343% | 0.150662% | 0.005722 | PASS
volume400_600_pares | 16 | 0.145105% | 0.954153% | 0.002932 | PASS
## CPC-01C/D
L200: 96 e 128 cubos, modos comuns preservados, banda esférica adicional entre pi*96/200 e pi*128/200. Diagnóstico 64³. Três configurações espaciais e uma temporal. Todos os critérios espaciais e temporais deste teste satisfeitos. Novos modos de alta frequência pouco alteram M_L nas escalas suavizadas adotadas; não implica irrelevância de estrutura submalha. Uma nova semente; não é convergência assintótica nem generalização para escalas menores. CPC-01A/B do Marco35 e C/D do Marco36: triagem operacional satisfeita no domínio R8/16, L200, PM, resoluções avaliadas. CPC-01 global pode ser encerrado operacionalmente para esse domínio, não como certificado geral; reabrir se mudar escala, modelo, observável ou tolerância.
## CPC-02B/C
Duas sementes acopladas por modos físicos comuns entre L200 e L400, não subvolumes encaixados. Coeficientes gaussianos padronizados iguais, amplitude física proporcional a L^(-3/2), outros modos independentes. Não eliminar variância cósmica. Média das duas sementes: memória e quartis passam em R8/R16, sigma R8 passa, sigma R16 falha (ambas as sementes separadamente também falham neste critério). O uso de 262144 IDs limita comparabilidade exata com Marco35, que usou todos os IDs. Não inferir tendência de convergência a partir de comparação de sementes diferentes.
Extensão L600 (uma semente, 192³ = 7077888 partículas): R8: M_L 0.876231→0.874695, sigma 0.419736→0.420368, todos passam; R16: M_L 0.951877→0.953258, sigma 0.207574→0.209555, todos passam. Não substituir as médias L200/400 por este par. CPC-02 permanece aberto: uma realização L600 não estima dispersão entre sementes.
## Controle analítico de volume
linear36.py calcula soma discreta da variância linear, integral contínua dos modos ausentes e variância de sigma² de campo gaussiano com pesos conjugados. Desvio relativo de sigma via método delta (aproximação), não incerteza da simulação PM. L400: fração longa R8=.4216%, R16=1.6864%; L600=.1057%/.4296%; L800=.0379%/.1548%. pair36.py calcula covariância linear nos modos compartilhados; correlação esperada das variâncias L200/400 ~.348/.335, desvio do log da razão de sigma ~3.34%/7.52% (independente ~3.78%/8.49%). Isso reduz, mas não elimina variabilidade. Não atribuir divergência não linear somente aos modos longos. Diagnóstico analítico posterior ao protocolo inicial.
## Controles e balanço
Resultados: 18 linhas, 9 novas evoluções concluídas. Máximos massa 5.319507e-09, identidade MC16 1.336897e-09, Parseval relativo 4.076097e-08; inicial M_L=1–1 por construção. Controles de triagem são diagnósticos correlacionados. Código de saída principal: 0; extensão: 0.
Positivo: CPC-01C e D satisfeitos no domínio, memória volumétrica L200/400 estável. Negativo: sigma R16 não passou L200/400; não se pode substituir a convergência da amplitude pela estabilidade de correlação. Inconclusivo: convergência volumétrica de ensemble, amplitude não linear em caixas maiores, generalização para outros modelos e observáveis. CPC-02C parcial (pareamento implementado, só duas sementes); CPC-03 a CPC-10 inalterados. Nenhuma nova evidência de física adicional; CPC-05 não iniciado. Próxima etapa: replicar L600 com sementes adicionais e congelar critério volumétrico; usar conjunto de volumes maiores se necessário. Não flexibilizar tolerâncias post-hoc.
