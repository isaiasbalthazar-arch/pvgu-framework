# FLOW-02 — Origem geométrica da coerência cinemática (15/12/2026)

EXPLORATORY_ONLY. SIG v0.10.1 RC homologado delimitado, gate confirmatório BLOCKED, 0 caixas, nada publicado.

## Errata do FLOW-01
RA está em graus; FLOW-01 multiplicou por 15. Números originais inválidos, preservados no Discovery Record 001 com errata. Correção aplicada em todo o FLOW-02 (`deg2rad(RA)`).

## Método documentado
- Dados: Cosmicflows-4 grupos, 38.057 linhas; seleção primária |Vpec|<3000 km/s e casca de distância; sem outra máscara no primário.
- Estimador: regressão V_i = monopolo + **B**·n̂_i por casca; amplitude |**B**|; monopolo absorve média/seleção grosseira.
- Sem peso e ponderado. Pesos w=1/σ², σ²=(H0·D·ln10/5·max(eDM,0,05))²+150², H0=70 km/s/Mpc.
- Nulo de embaralhamento: permutar V entre posições na casca, 2.000 permutações, p=(1+#≥obs)/2001. Destrói coerência espacial; não é nulo cosmológico.
- Família primária: 7 cascas não sobrepostas; Bonferroni e Benjamini–Hochberg reportados.
- Mocks ΛCDM (FLOW-02G): campo gaussiano linear de velocidades, P(k) BBKS Γ=0,21, σ8=0,81, h=0,7, f=0,48, 600 modos, 300 mocks, mesmas posições/seleção e ruído gaussiano σ_i; sem função de seleção/Malmquist/sistemáticas. Nulo físico aproximado.

## FLOW-02A/B — cascas não sobrepostas e direção
| Casca Mpc | n | |B| sem peso | |B| ponderado | p embaralh. pond. | p Bonferroni | RA | Dec | l | b | mediana mock pond. | p mock |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0–25 | 1025 | 240.2 | 340.7 | 0.0005 | 0.0035 | 178.1° | -37.5° | 290.1° | 23.9° | 433 | 0.688 |
| 25–50 | 1921 | 64.7 | 89.6 | 0.0005 | 0.0035 | 170.8° | -64.5° | 293.6° | -3.2° | 336 | 0.987 |
| 50–75 | 2642 | 45.8 | 41.5 | 0.0685 | 0.4793 | 183.1° | -50.4° | 296.6° | 12.0° | 276 | 1.000 |
| 75–100 | 2852 | 108.5 | 81.4 | 0.0020 | 0.0140 | 196.8° | -40.2° | 306.2° | 22.5° | 256 | 0.963 |
| 100–150 | 5123 | 180.0 | 127.9 | 0.0005 | 0.0035 | 176.7° | -67.2° | 296.7° | -5.1° | 233 | 0.890 |
| 150–200 | 4288 | 200.7 | 135.1 | 0.0310 | 0.2169 | 169.6° | -8.0° | 266.9° | 48.2° | 238 | 0.857 |
| 200–300 | 8065 | 518.8 | 227.3 | 0.0005 | 0.0035 | 181.0° | 31.2° | 188.4° | 78.9° | 226 | 0.498 |

Ângulos entre direções ponderadas de cascas adjacentes: 27,3°; 15,5°; 13,9°; 29,1°; 59,3°; 40,8°. Direção razoavelmente estável até 150 Mpc (l≈290–306°), gira depois. Ângulo ao ápice do dipolo CMB por casca: 32,0°; 57,6°; 45,2°; 42,1°; 60,6°; 1,9°; 40,2° — sem alinhamento estável simples.

Corrigido cumulativo: D<50 sem peso 113,1 / ponderado 259,8 km/s; D<100 86,7 / 209,2; 100–200 133,6 / 114,6. Não há curva radial homogênea simples; monopolo ponderado cresce de ~0–5 km/s (<50 Mpc) para 60–87 km/s (>50 Mpc), aviso de seleção/Malmquist.

## FLOW-02C — ponderação, incertezas e coluna de velocidade
Sensibilidade extrema perto: D<50 Vpec sem peso 113,1; ponderado 259,8; Vpds ponderado 364,9; Vpwf ponderado 63,4 km/s. σ_v=0 eleva Vpec ponderado a 594,5; σ_v=300 reduz a 188,5. Em 50–100 Mpc: Vpec pond. 54,2; Vpwf 53,9; Vpds 237,1. Em 100–200: Vpec=Vpwf 114,6; Vpds 435,0. Ou seja, a amplitude depende fortemente de reconstrução DS/WF e ponderação; nenhum número único deve ser citado sem estimador/coluna.

## FLOW-02D — máscaras, seleção e cobertura
|glat|>20 muda pouco D<50 (255,0) e 100–200 (106,5). Hemisférios galácticos divergem em 50–100 (116,6 vs 63,7) e 100–200 (67,2 vs 166,7): cobertura/seleção importam. Jackknife por octantes: D<50 235,5–276,4 km/s, ângulo máx. 6,3°; 50–100 45,0–74,1, 17,4°; 100–200 100,7–129,8, 8,3°. Fração |glat|<10 cai de 4,4% (<50 Mpc) a 0,02% (200–300); norma do n̂ médio sobe a 0,64 em 200–300 Mpc, cobertura muito anisotrópica longe. Mediana eDM 0,39–0,51 mag; σ mediano estimado 243 km/s (0–25) a 3.994 km/s (200–300).

## FLOW-02E — comparação convencional
Vpwf (Watkins–Feldman) e Vpds (Davis–Scrimgeour) divergem fortemente; Vpec é rampa entre ambos. O sinal corrigido é compatível com organização gravitacional convencional e com artefatos de seleção/reconstrução. Nenhuma comparação com campo de densidade foi forçada.

## FLOW-02F — densidade/marés
NÃO EXECUTADO. O FITS CF4 de densidade não tem WCS/unidades certificados e está em quarentena; operadores não autorizados. Só após certificação espacial.

## FLOW-02G — mocks ΛCDM
Contra mocks correlacionados nas mesmas posições/erros, amplitudes ponderadas observadas ficam abaixo ou perto da mediana mock em todas as cascas (p mock 0,50–1,00). Não há excesso de amplitude perante o nulo físico aproximado. O p pequeno do embaralhamento mede coerência espacial real, esperada em ΛCDM, não anomalia.

## Veredito
FLOW-01 original inválido por unidade de RA; FLOW-02 corrigido mostra coerência cinemática espacial perante embaralhamento, direção moderadamente estável até ~150 Mpc, mas amplitude fortemente dependente de coluna/ponderação/máscara e sem excesso perante mocks ΛCDM aproximados. Compatibilidade convencional; evidência PVGU/nova física não estabelecida. Publicação somente após reprodução independente, função de seleção/covariância e mocks com seleção/Malmquist.
