# PVGU — REFOUNDATION — Memória Cósmica 02
9 de dezembro de 2026. Continuação delimitada da reprodução de Sheng et al., DOI 10.1038/s41550-026-02948-w, dados Zenodo 20263913.
## Objetivo
Avaliar sensibilidade da associação de rotações ao plano de projeção e ao nulo espacial, não introduzir novos mecanismos nem inferir a origem pré-Big Bang.
## Método
projection_controls.py verifica MD5 dos três arquivos originais e reutiliza apenas funções de leitura da célula 5 do notebook. Conserva primeira ocorrência de cada ID (767), normaliza G e R, estima posição do observador por mínimos quadrados G·(x-o)=0 em 383 IDs sorteados com seed 9122027, verifica 384 reservados; não representa validação documental independente. Reprojeta G e R no plano perpendicular à linha de visada de x, normaliza. Seis quantis de massa e escala discreta mais próxima de 0.8 rq da mediana linear de massa do bin, pesos sqrt(beta_TT) normalizados por bin. Soma de médias de cinco bins superiores (639 IDs) e controle com seis (767). Sem otimização do sinal. Nulo condicional de inversão de sentido ou rotação uniforme no próprio plano tangente (ângulo comum por bloco; direção local n), para indivíduos e blocos cúbicos eulerianos L=20,40,80 Mpc/h, oito origens relativas (0 ou meio bloco por eixo). Variância exata condicional: sinais sum A_b^2; ângulos 1/2 sum(A_b^2+B_b^2), onde A_b e B_b são coeficientes agregados de cos e sin. 40000 realizações por configuração, p unilateral corrigido (k+1)/(N+1). Não converte Z em sigma gaussiano. 100 configurações, 4 milhões de estatísticas simuladas, não independentes entre configurações. Blocos preservam sinais/ângulos relativos sob ação comum, não toda covariância ou geometria de transporte paralelo. Não são mocks físicos; simetria condicional e independência entre blocos assumidas. O ajuste da origem não usa jR nem maximiza sinal.
## Resultados
o=(30.004819,369.997105,369.994770). Resíduos absolutos de produto escalar normalizado mediana no holdout 7.86488e-5 G, 8.53913e-5 R; máximos .00556794, .00546453. Alteração máxima da média de bin 1.2549e-7. Soma 5 bins 0.791270861; 6 bins 0.745768736 (estatísticas distintas). 
   sample  mode  block     Zmin     Zmax  p_MC_min  p_MC_max  exceedances_max  n_blocks_min  n_blocks_max
five_bins angle      0 5.279851 5.279851  0.000025  0.000025                0           639           639
five_bins angle     20 5.137751 5.314218  0.000025  0.000025                0           423           434
five_bins angle     40 4.775085 5.321473  0.000025  0.000025                0           216           234
five_bins angle     80 3.868105 4.661191  0.000025  0.000050                1            73            83
five_bins  sign      0 5.132241 5.132241  0.000025  0.000025                0           639           639
five_bins  sign     20 4.926198 5.150943  0.000025  0.000025                0           423           434
five_bins  sign     40 4.258639 4.941573  0.000025  0.000025                0           216           234
five_bins  sign     80 3.046086 3.981493  0.000025  0.000125                4            73            83
 six_bins angle      0 4.546742 4.546742  0.000025  0.000025                0           767           767
 six_bins angle     20 4.413674 4.571731  0.000025  0.000075                2           458           473
 six_bins angle     40 4.231921 4.626961  0.000025  0.000050                1           225           241
 six_bins angle     80 3.622266 4.148276  0.000025  0.000025                0            73            83
 six_bins  sign      0 4.416174 4.416174  0.000025  0.000025                0           767           767
 six_bins  sign     20 4.193052 4.418381  0.000025  0.000050                1           458           473
 six_bins  sign     40 3.892642 4.454928  0.000025  0.000075                2           225           241
 six_bins  sign     80 2.852669 3.671024  0.000025  0.000375               14            73            83

## Balanço
Positivo: correção da projeção praticamente não altera a associação, positiva nos cinco bins superiores; associação permanece superior ao nulo em todos os controles escolhidos. 
Negativo: magnitude padronizada depende da escala e origem dos blocos e inclusão do primeiro bin. Limite mais baixo Z=2.852669, 14 excedências/40000, p_MC=15/40001, sob um nulo condicional específico; não é uma significância observacional definitiva nem prova de robustez geral. 
Inconclusivo: covariância física realista, janela observacional, independência ELUCID, capacidade discriminante de condições primordiais, contribuição metodológica original. 
## Decisão
Encerrar este controle delimitado. Retomar evolução temporal da informação geométrica em Gênese 01, com foco na preservação/transformação de correlações, não em uma extensão da gravitação. Nenhuma evidência nova da TRME. Não foram feitos novos downloads. Log inclui erro de inicialização do ambiente de planilhas, sem efeito na execução, exit 0. 
