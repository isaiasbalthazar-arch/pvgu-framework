# PVGU — REFOUNDATION | GÊNESE 02
**Registro de 9 de dezembro de 2026 — Isaías Balthazar da Silva**
## Objeto
Aplicação de MC-14 a MC-16 do Mathematical Core 1.0 à evolução de uma realização cosmológica convencional. Medir correlações temporais dos tensores de maré, não uma nova lei física ou a quantidade de informação primordial em bits.
## Proveniência e reprodução
O pacote PVGU_GENESE01.zip foi recuperado do ambiente. Todos os 11 membros enumerados no manifesto de Gênese 01 tiveram SHA-256 conferido. Código original e snapshots preservados sem alteração. Os campos PM e ZA de todas as cinco épocas (10 campos) foram reproduzidos com diferença máxima absoluta zero. Os snapshots originais continham densidade, não trajetórias. Gênese 02 reexecuta a dinâmica com identificadores de partículas fixos na ordem da malha inicial; posições comóveis periódicas em float64, em Mpc/h, para PM48/20261208.
## Método
Malha e partículas 64^3, caixa 200 Mpc/h, cosmologia plana de matéria fria e Λ com Ωm=0,315, h=0,674, ns=0,965 e normalização da realização σ8=0,811. Espectro de transferência aproximado, sem BAO explícitas; condições iniciais Zel'dovich em a=0,02 (z=49). Sem radiação explícita na expansão, hidrodinâmica, baryonic feedback ou evolução relativística completa. PM com CIC e integração temporal kick-drift-kick; 48 ou 96 passos nominais (arredondamento por intervalo). Duas sementes 20261208 e 20261209. ZA usa as mesmas fases e amplitude inicial, crescimento linear e deslocamento Zel'dovich, mas densidade obtida por deposição de partículas; não é um campo euleriano estritamente linear.
Para cada época e escala R=8 ou 16 Mpc/h, FFT do contraste depositado, exclusão DC e planos de Nyquist, filtro gaussiano exp(-k²R²/2). Sij=(kikj/k²−δij/3)δ_R. Seis componentes simétricas com sqrt(2) nas componentes fora da diagonal preservam a norma de Frobenius. Amostragem trilinear periódica nas posições da mesma partícula. M_E e M_L são produtos internos normalizados, não centrados; comparação escalar inclui tanto produto normalizado quanto Pearson centrado em partículas. Alinhamento local é a média/mediana dos cossenos de Frobenius ponto a ponto. Todos os 262.144 pares são válidos em cada configuração. Quartis definidos pela densidade inicial amostrada nas partículas, sem seleção pelo resultado final. Uma única permutação fixa de identificadores iniciais é apenas controle descritivo, não distribuição nula espacial.
## Resultados
case     seed    R      M_E      M_L  delta_L_uncentered  delta_L_pearson  mean_local  p10_local  frac_positive  shuffle_M_L
PM48 20261208  8.0 0.897531 0.881792            0.779224         0.865486    0.904440   0.768317       0.996651    -0.000277
PM48 20261208 16.0 0.978853 0.957146            0.887314         0.947771    0.956538   0.898517       0.999630     0.001494
  ZA 20261208  8.0 0.933752 0.888335            0.773214         0.882915    0.889919   0.731017       0.994892    -0.000315
  ZA 20261208 16.0 0.986796 0.954659            0.883703         0.949123    0.949778   0.880761       0.999397     0.001510
PM96 20261208  8.0 0.897302 0.881515            0.778873         0.865160    0.904245   0.767835       0.996643    -0.000278
PM96 20261208 16.0 0.978802 0.957048            0.887103         0.947646    0.956445   0.898288       0.999630     0.001494
PM48 20261209  8.0 0.889968 0.881677            0.777124         0.862044    0.899699   0.761253       0.995518     0.001020
PM48 20261209 16.0 0.976126 0.954974            0.887447         0.946502    0.947406   0.877405       0.998615     0.000189
  ZA 20261209  8.0 0.932370 0.891388            0.772992         0.881117    0.889919   0.731362       0.995411     0.001021
  ZA 20261209 16.0 0.986682 0.954873            0.885541         0.949756    0.945148   0.868034       0.999008     0.000154

Quartis de densidade inicial (1 menor, 4 maior), PM48, z=0:
    seed    R  quartile      M_L  delta_L_uncentered  mean_local
20261208  8.0         1 0.921970            0.913418    0.932695
20261208  8.0         2 0.908845           -0.032204    0.913453
20261208  8.0         3 0.895658            0.801464    0.896265
20261208  8.0         4 0.868033            0.938523    0.875346
20261208 16.0         1 0.968325            0.965807    0.965153
20261208 16.0         2 0.962507            0.189747    0.958072
20261208 16.0         3 0.958877            0.892748    0.954438
20261208 16.0         4 0.954574            0.977403    0.948486
20261209  8.0         1 0.919853            0.909459    0.930565
20261209  8.0         2 0.912372           -0.016534    0.917578
20261209  8.0         3 0.894109            0.775642    0.897441
20261209  8.0         4 0.863533            0.937770    0.853209
20261209 16.0         1 0.963344            0.966774    0.962641
20261209 16.0         2 0.965369            0.338408    0.956007
20261209 16.0         3 0.958914            0.858656    0.950515
20261209 16.0         4 0.941635            0.978596    0.920462

## Controles
- Identidade MC-16: erro absoluto máximo M_E−δ_E em todas as 50 linhas = 2.026e-09.
- Erro máximo de conservação da massa (média do campo CIC menos 1) = 1.119e-09.
- PM48 vs PM96 na semente original: diferença absoluta de M_L final ~0,000277 (R8) e ~0,000098 (R16).
- PM48 nas duas sementes: M_L final ~0,8817–0,8818 (R8) e ~0,9550–0,9571 (R16).
- ZA: correlações finais comparáveis, portanto persistência não requer mecanismo adicional de memória.
- Permutação de identidades: máximo absoluto M_L em todas as linhas 1.510e-03. Não é p-valor; não preserva dependência espacial.
## Interpretação
M_L decresce desde 1 por construção. O alinhamento local é alto, mas não uniforme; na semente original, R8, P10=0,768317 e mediana=0,953042, R16 P10=0,898517 e mediana=0,979299. Quartis iniciais mais densos geralmente sofrem maior alteração tensorial no modelo PM, mas não há ordenação estrita em todos os casos (R16, segunda semente). A correlação tensorial lagrangiana difere da correlação escalar no mesmo conjunto de partículas; isso NÃO demonstra ganho informacional independente em relação ao campo completo de densidade. O tensor é transformação determinística não local desse campo. O Pearson escalar centrado e o produto escalar não centrado respondem diferentemente à mudança da média ponderada por massa, especialmente no segundo quartil próximo de contraste zero. Não interpretar a diferença como evidência de nova física.
A correlação de um campo normalizado não mede porcentagem de informação preservada nem magnitude física de Weyl. A escala inicial z=49 não acessa diretamente inflação, contração ecpirótica ou condições pré-Big Bang. A comparação observacional MaNGA/ELUCID (Memória Cósmica 01–02) tem um observável distinto (spin projetado), não constitui validação de M_L temporal. Não há teste observacional temporal novo nesta etapa.
## Balanço
Positivo: reprodução exata, trajetórias preservadas, identidade MC-16 confirmada, padrão replicado em segunda semente e refinamento temporal.
Negativo: nenhuma necessidade de nova física; ZA produz memória semelhante. Não há teste independente da gravitação, convergência espacial ou de volume, e a amostra de sementes é pequena.
Inconclusivo: valor diagnóstico adicional perante descritores escalares/ambientais convencionais; robustez em simulações maiores com diferentes condições iniciais; relação quantitativa com observáveis galácticos.
## Critério de continuidade
Não ampliar o programa para um catálogo de novos indicadores. Próxima prioridade: convergência espacial e de volume com fases compatíveis, antes de interpretar diferenças pequenas; posteriormente, formular teste explícito de ganho preditivo condicional em dados reservados, com observável físico identificável e simulações calibradas. Não reativar a TRME.
## Reprodução
`python genese02.py` na pasta contendo `genese01.py` e `snapshots.npz`. Gera memory.csv (50 linhas), conditional.csv (200), reproduction.csv (10) e trajectories_PM48.npz. O identificador de partícula é o índice da malha de origem. Os arquivos resultantes são numéricos/sintéticos, não observações.
