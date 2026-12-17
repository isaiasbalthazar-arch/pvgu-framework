# PVGU — REFOUNDATION R0.17 — E18 aprofundamento (08/12/2026)

## Objetivo e resultados
Com base no E18 piloto R0.16, testar se a maré em r=Rv apresenta contraste localizado em relação a centros de controle e quantificar a referência esférica. Protocolo exploratório registrado antes dos cálculos. Foram processados os arquivos originais BORG Density, T-web e Voids, hashes SHA-256 iguais aos do manifesto BORG-02. Velocity nesta sessão tem 351535104 bytes e SHA diferente do registrado (422241893 bytes); excluído. Não implica corrupção da cópia armazenada pelo usuário. O alinhamento astronômico BORG–CF4 não foi resolvido nesta etapa.

## Base matemática
Poisson normalizada ∇²φ=δ, S=Hessφ−δI/3, Q=3/2 tr S². Para esfera: Q_sph=(δ̄(<r)−δ_shell(r))². Para qualquer tensor S sem traço, em base com eixo radial n, tr S² >= (3/2)S_nn², logo Q >= (9/4)S_nn². A média angular de S_nn é (2/3)(δ_shell−δ̄(<r)), por Gauss aplicado ao potencial e derivação radial. Jensen dá <Q>_Ω >= Q_sph. Hipóteses: campos suficientemente suaves, esferas completas, Poisson normalizada, sem contribuição de DC. A quadratura discreta aproxima essa desigualdade; não é decomposição ortogonal exata das componentes nem atribuição causal a filamentos.

## Método
Raízes dos catálogos constrained 1–3, Rv>=20 Mpc/h, margem 2Rv+24 Mpc/h, centro e raios no sistema de caixa usado no piloto. Suavização 8,16 Mpc/h; modo DC e planos Nyquist removidos como no piloto; 256 direções Fibonacci, 21 raios de 0 a 2Rv. Q calculado sobre média posterior, não média posterior de Q. KL central >=0.1,0.5. Para cada centro, banco determinístico de 512 candidatos a 2–4Rv, mesma margem, raio e corte KL; calipers de delta, KL, grad delta e distância ao observador como protocol.md. Seleção pelo menor escore sem usar Q; os controles não são necessariamente não-vazios, e podem compartilhar regiões. Contrastes pareados Q(Rv)-Q(0) e Q(Rv)-0.5[Q(.5Rv)+Q(1.5Rv)]. Sem p-valores, inferência de independência ou covariância conjunta. Não foi executada análise de sensibilidade de quadratura angular, nem controles por blocos, nem validação em outros catálogos ou campos individuais. 

## Resultados
252 linhas de perfis, 12 linhas de pareamento e 24 contrastes, executados em subprocesso com código de retorno 0. O log inclui um aviso/traceback de inicialização de um componente alheio à análise científica, seguido da execução completa. Identidade média Q=var(delta) recuperada com erro relativo 0 e 1.19e-7. Nenhuma violação amostral Q_sph>Q entre os raios/objetos considerados. Em r=Rv, KL>=.5, medianas das razões Q_sph/Q em 8 Mpc/h: 3.711%,4.080%,3.329%; 16 Mpc/h: 1.423%,1.999%,0.704%. Isso não é decomposição causal exata da maré total.
Maior Q mediano na grade em KL>=.5: 8 Mpc/h r/Rv=2,2,.6; 16 Mpc/h=1.9,1.9,1.1. Não há máximo universal em Rv. Nos casos r=2 o pico físico pode estar fora do domínio.
Pareamento KL>=.1: 8 Mpc/h 87/136,74/122,69/130; 16 Mpc/h 113/136,103/122,111/130. KL>=.5: 8 Mpc/h 14/42,8/33,8/37; 16 Mpc/h 26/42,19/33,27/37. Cobertura limitada, sobretudo no corte rigoroso.
Medianas pareadas do contraste de pico com controle, KL>=.1, 8 Mpc/h: +0.002267,-0.001110,-0.004058; 16 Mpc/h +0.000180,-0.000087,+0.000093. P10–P90 inclui zero em todas as 12 configurações para esse contraste; isso não é intervalo de confiança. Os sinais variam; não há suporte robusto a um pico universal.

## Balanço
Positivos: recuperação da identidade FFT; teste de limite esférico; perfil radial mais fino; controle pareado sem Q; separação entre anisotropia convencional e pico localizado.
Negativos: máximo não universal, contraste controlado inconsistente; dependência de escala e corte; nenhuma evidência de resposta adicional do vácuo.
Inconclusivos: localização astronômica externa e alinhamento CF4; correlações entre catálogos, incertezas conjuntas e efeito de usar centros de realizações individuais sobre média posterior; velocidade radial por cópia incompleta; sensibilidade ao pareamento e quadratura. Próximo: recuperar Velocity íntegro sem solicitar novo download, validar coordenadas externamente; repetir perfis radiais com campos individuais se disponíveis e controles espaciais. E19 não executado; exige um observável efetivamente sensível ao mecanismo adicional e independente da reconstrução.

## Reprodutibilidade
python e18_deep.py /caminho/arquivos /caminho/saida
A dependência e18_pilot_dependency.py reproduz funções de carregamento do piloto; protocolo e logs preservados. O teste foi realizado sobre reconstruções baseadas em observações, não dados observacionais brutos. Nenhuma mudança no status do PVGU original.
