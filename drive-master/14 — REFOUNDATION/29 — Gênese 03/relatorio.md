# PVGU — REFOUNDATION | Gênese 03
9 de dezembro de 2026 — Isaías Balthazar da Silva
## Objetivo
Teste de sensibilidade da memória lagrangiana MC-14 à resolução das forças e amostragem de partículas. Simulação sintética ΛCDM, não evidência observacional. 11 arquivos da Gênese 02 verificados por SHA-256.
## Método
Caixa periódica 200 Mpc/h; z=49,9,3,1,0; mesmos parâmetros, 48 passos nominais, CIC, FFT, remoção DC/Nyquist, diagnóstico comum em malha 64³, R=8,16 Mpc/h. Forças em malhas 64³,96³,128³ mantendo 64³ partículas, sementes 20261208 e 20261209 (64³ da segunda disponível na Gênese 02). Refinamento conjunto 96³ e 128³ partículas somente semente 20261208, deslocamentos iniciais interpolados por Fourier do campo 64³, sem modos novos. Massa normalizada ao número de partículas. Cada correlação usa os mesmos IDs dentro da execução, não entre diferentes cargas.
## Resultados
        case     seed    R  particles      M_L  delta_L_pearson  mean_local
     mesh128 20261208  8.0     262144 0.816124         0.781553    0.807821
     mesh128 20261208 16.0     262144 0.923908         0.891585    0.911996
     mesh128 20261209  8.0     262144 0.815302         0.771650    0.804404
     mesh128 20261209 16.0     262144 0.924801         0.895785    0.904540
mesh128_P128 20261208  8.0    2097152 0.871555         0.856383    0.890780
mesh128_P128 20261208 16.0    2097152 0.952048         0.941670    0.950465
      mesh64 20261208  8.0     262144 0.881792         0.865486    0.904440
      mesh64 20261208 16.0     262144 0.957146         0.947771    0.956537
      mesh96 20261208  8.0     262144 0.864875         0.848575    0.881359
      mesh96 20261208 16.0     262144 0.949902         0.938869    0.947300
      mesh96 20261209  8.0     262144 0.865132         0.846091    0.877103
      mesh96 20261209 16.0     262144 0.948156         0.938837    0.938510
  mesh96_P96 20261208  8.0     884736 0.875331         0.861785    0.897511
  mesh96_P96 20261208 16.0     884736 0.953796         0.944508    0.953024
## Ambiente
R8 em z=0:
quartile                      1         2         3         4
case         seed                                            
mesh128      20261208  0.814752  0.811757  0.816055  0.830059
             20261209  0.817608  0.818658  0.810537  0.822747
mesh128_P128 20261208  0.912999  0.896611  0.882610  0.858247
mesh64       20261208  0.921970  0.908845  0.895657  0.868033
mesh96       20261208  0.895447  0.884665  0.875422  0.856457
             20261209  0.894849  0.889110  0.873535  0.852276
mesh96_P96   20261208  0.918888  0.903515  0.889606  0.861236
## Interpretação
Refinar apenas a malha altera substancialmente a memória; com amostragem conjunta, a diferença entre 96 e 128 é 0,4313% R8 e 0,1833% R16. O ordenamento ambiental em R8 persiste nas três cargas conjuntas, mas não nas execuções de 128³ com partículas fixas, evidenciando sensibilidade à discretização. Não há garantia de convergência assintótica; faltam volume, modos de alta frequência, sementes do refinamento conjunto, diagnóstico de malha mais fina, refinamento temporal nas maiores cargas. A mudança de amostragem pode influenciar força e diagnóstico; não se isolou a causa única. Sem estimativa de frequência: cinco épocas são insuficientes. Nenhum teste novo com dados reais; MaNGA/ELUCID não mede diretamente MC-14.
## Controles
Erro máximo de massa 9,175e-10; erro MC-16 máximo 2,078e-9. Logs incluem aviso de inicialização de biblioteca de planilha não utilizada, mas ambas as execuções retornaram código 0. 70 linhas de memória, 280 condicionais.
## Balanço
Positivo: estabilidade aproximada com refinamento conjunto e ordem ambiental em R8. Negativo: forte sensibilidade à amostragem; ausência de necessidade de nova física. Inconclusivo: convergência de volume, frequência, ganho preditivo e validação independente.
