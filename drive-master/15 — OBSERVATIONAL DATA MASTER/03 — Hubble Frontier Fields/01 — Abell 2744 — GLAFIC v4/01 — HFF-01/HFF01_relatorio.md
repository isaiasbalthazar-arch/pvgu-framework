# HFF-01 — Abell 2744 GLAFIC v4
8 de dezembro de 2026 — PVGU Refoundation, dados observacionais reconstruídos.

## Proveniência
Três FITS best-fit e ReadMe de Kawamata, Oguri e Ishigaki (23/10/2017), recebidos do usuário. Fonte: https://archive.stsci.edu/pub/hlsp/frontier/abell2744/models/glafic/v4/
Citações exigidas pelo ReadMe: Oguri (2010), PASJ 62, 1017; Kawamata et al. (2016), ApJ 819, 114, DOI 10.3847/0004-637X/819/2/114; Kawamata et al. (2017), arXiv:1710.07301 (publicado posteriormente). Redshift do aglomerado 0.308: https://doi.org/10.1093/mnras/stz1950. Cosmologia de referência plana Om=0.3, H0=70 (escolhida conforme literatura GLAFIC).
ReadMe: normalização DLS/DOS=1, 45 sistemas (24 spec-z), 132 imagens, chi2/dof 130.2/134 e RMS 0.42 arcsec; 100 mapas MCMC de 0.3 arcsec/pix disponíveis, ainda não recebidos.
## Validação
FITS primários float32 big endian, 5366 x 6100, 0.03 arcsec/pixel, WCS TAN FK5 J2000 coincidente; 32.732.600 pixels por mapa, todos finitos; tamanhos coerentes com cabeçalhos e padding FITS. Sem checksum publicado comparado; SHA256 local no manifesto. Astropy indisponível; leitor restrito a este formato primário, não leitor FITS genérico. Os valores são mapas do modelo, não medidas diretas pixel a pixel.
## Métodos e resultados
Gamma=hypot(gamma1,gamma2). Componentes médias em blocos não sobrepostos de 10,20,40 pixels (0.3,0.6,1.2 arcsec); descartadas sobras nas bordas. Magnificação assinada mu=1/det, det=(1-beta*kappa)^2-beta^2*Gamma^2; beta=1-chi(zl)/chi(zs) para cosmologia plana. Computado sobre malha nativa para zs=1,2,4,9. Fração do plano de imagem com |mu|>10: 3.5832%, 6.7882%, 8.3614%, 9.4279%; paridade negativa 3.1577%, 5.3103%, 6.9271%, 8.1602%. Beta(z=2)=0.7637542773. Área de pixels, não probabilidade de fontes; sem confronto com magnif oficial.
Em 0.4<=kappa<0.6 (beta=1), Gamma P90/P10=4.629806,4.607067,4.597849 nas três escalas; n=51077,12776,3185. Em 0.3 arcsec: P10=.1097823, mediana=.3318038, P90=.5082710. Não comparar numericamente com Q 3D do BORG: grandezas distintas.
Coerência C2=mean Re(u(x)conj(u(x+d))), u=(gamma1+i gamma2)/Gamma. Pares horizontais/verticais com Gamma>=.05 em ambos. Em 0.3 arcsec, C2=.961931,.922889,.836439,.613300,.118383 para separações 3.6,7.2,14.4,28.8,57.6 arcsec. Não teste nulo, sem p-valor: pares correlacionados, modelo suave, geometria convencional, bordas e seleção influenciam. Não comparável diretamente aos eixos de imagens múltiplas E07-E09.
## Interpretação
Dissociação entre convergência e cisalhamento e coerência direcional dependente da distância aparecem no modelo paramétrico de lente baseado em observações. Resultados esperados pela relatividade geral; nenhuma medida de impedância, nenhuma separação de matéria ordinária/escura. Não são confirmação independente da gravidade. A magnificação é previsão do mesmo modelo. Incertezas MCMC, outro modelo, catálogo independente e calibração do mapa de magnificação ainda pendentes.
## Reprodutibilidade
hff01.py aceita diretório de entrada e saída. checks.csv, manifest.csv, optical_native.csv, conditional.csv, coherence.csv, block_summary.csv, hff01_maps.png, run.txt. Mapas de visualização em blocos 0.3 arcsec; |mu| limitado a 100 apenas na figura. Dados originais não alterados.
