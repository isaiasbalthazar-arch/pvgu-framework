# REFOUNDATION — MEMÓRIA CÓSMICA 01
9 de dezembro de 2026. Reprodução de TTT_main.ipynb, Zenodo 20263913, artigo DOI 10.1038/s41550-026-02948-w.

## Proveniência
Três arquivos originais anexados pelo pesquisador; MD5 coincidentes com os valores informados no repositório. jR possui 50 escalas 0,2–10 Mpc/h, 781 vetores por escala, todos finitos e não nulos. 767 MaNGA_ID únicos; 14 registros excedentes; vetores jR dos IDs repetidos coincidem exatamente em todas as escalas. jR não contém IDs, associação por ordem de linhas fornecida.

## Reprodução
reproduce.py executa células 1,3,5,7,9,11,14 do notebook, alterando caminho e backend gráfico. 40000 permutações, seed 12345. Resultados Z 7.030168, 6.300433, 5.884489 (ver original.csv). Pico global ponderado mu=0.13086898 em 3.4 Mpc/h. Cinco bins superiores combinados, primeiro excluído como no original. Os dois bins com escolhas manuais são mantidos na reprodução.

## Sensibilidade
controls.py usa seed 9122026, 40000 repetições, normaliza vetores, peso beta_TT^0.5, recalcula seis quantis para cada amostra. Mantém cinco bins superiores, escala fixa mais próxima de 0.8 rq mediano, janela reotimizada arredondada como notebook (0.5–1.1 rq), maximização simétrica observação/nulos. Mesma permutação dentro do bin para todas as escalas por repetição, somas conjuntas dos bins. Identificadores únicos: primeira ocorrência, sem ajuste posterior.
Z escala fixa 6.263400 (781) e 6.069443 (767); máximo na janela 6.279121 e 6.056034. Z é padronização, não conversão de p empírico em sigma gaussiano.
Controle exploratório de inversões de sentido na escala fixa, por registro ou blocos cúbicos eulerianos 20/40/80 Mpc/h, origem fixa zero; mesma inversão em todos os bins de um bloco, soma dos cinco bins. Z em amostra única 5.126191, 5.062028, 4.483185, 3.965714. 77 blocos não nulos no caso 80. Nenhuma excedência em 40000 em cada configuração; p Monte Carlo corrigido 1/40001, não prova cauda de 6 sigma. Hipótese de simetria de sinais e limites dos blocos não validados. Inversão individual em 781 não agrupa duplicatas; preferir controle 767. Permutação original mistura vetores de diferentes linhas de visada; controle de sinais preserva eixos projetados. Não valida independência entre galáxias nem reconstrói ELUCID. Não foram executadas células finais de plotagem do notebook, irrelevantes ao cálculo. Logs incluem aviso de inicialização do ambiente de planilhas sem relação com a execução, exit 0.

## Balanço
Positivo: reprodução numérica e associação positiva após deduplicação e permutações compartilhadas.
Negativo: magnitude padronizada sensível à estrutura do nulo; ausência de acesso ao campo primordial integral, nenhuma confirmação de TRME ou cosmologia ecpirótica.
Inconclusivo: significância com covariância realista, seleção dos bins, geometria da janela observacional, independência da reconstrução ELUCID, originalidade dos descritores adicionais.
Próxima etapa: controle de projeção por linha de visada e blocos com deslocamentos de origem, mantendo escala fixa, amostra única e sem novas hipóteses. Nenhum download adicional necessário.
