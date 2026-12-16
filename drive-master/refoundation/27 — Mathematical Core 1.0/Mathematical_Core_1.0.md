# PVGU — REFOUNDATION | Mathematical Core 1.0
9 dezembro 2026 — Isaías Balthazar da Silva
Status: consolidação matemática de referência, não nova teoria ou validação empírica.

## Escopo
Como a informação geométrica se transforma durante a organização gravitacional da matéria? Questão subordinada: a resposta efetiva necessita de física além da RG? TRME e campo adicional histórico em reserva. Física conhecida como hipótese nula; uma etapa por vez. Equações fundamentais, aproximações e diagnósticos não devem ser confundidos.

## Convenções e núcleo
Assinatura -+++. R^rho_{sigma mu nu}=∂_mu Γ^rho_{nu sigma}−∂_nu Γ^rho_{mu sigma}+Γ^rho_{mu lambda}Γ^lambda_{nu sigma}−Γ^rho_{nu lambda}Γ^lambda_{mu sigma}. No bloco relativístico, x^0=ct, u=dx/d(cτ), u.u=−1. Coordenadas comóveis x com dimensão de comprimento; a adimensional. Para desvio geodésico com τ em segundos, V=dx/dτ=c u.

MC-01: G_ab+Λg_ab=8πG T_ab/c⁴; ∇_a T^ab=0.
MC-02: R_abcd=C_abcd+(g_ac R_bd−g_ad R_bc−g_bc R_ad+g_bd R_ac)/2−R(g_ac g_bd−g_ad g_bc)/6.
MC-03: E_ab=C_acbd u^c u^d; B_ab=(*C)_acbd u^c u^d; W=C_abcd C^abcd=8(E:E−B:B). W não é sempre positivo, não é entropia.
MC-04: D²ξ^a/Dτ²=−R^a_{bcd} V^b ξ^c V^d. A equação usa Riemann completo, não apenas Weyl.
MC-05: FLRW plana ds²=−c²dt²+a²dx²; H²=H0²[Ωr0/a⁴+Ωm0/a³+ΩΛ0]; a=1/(1+z); C=0 no fundo exato. Não descreve origem da matéria nem ressalto.
MC-06: δdot+a⁻¹∇·[(1+δ)v]=0; vdot+Hv+a⁻¹(v·∇)v=−a⁻¹∇U; ∇²U=4πG a² ρbar δ. v=a xdot. Fluido frio antes de shell crossing; partículas xddot+2H xdot=−a⁻²∇U. Alternativa collisionless: p=a² xdot; ∂t f+(p/a²)·∇x f−∇x U·∇p f=0, ρ=a⁻³∫f dp (f massa por volume de fase comóvel).
MC-07: Dddot+2H Ddot−4πGρbar D=0; δ(k,a)=D(a)δ0(k), modo crescente sub-horizonte de matéria fria, crescimento independente de escala. Não aplicar ao universo primordial completo, pressão, neutrinos relevantes ou modos relativísticos.
MC-08: U=4πGa²ρbar φ; ∇²φ=δ; T_ij=∂i∂jφ; S=T−δ I/3; S(k)=(k_i k_j/k²−I_ij/3)δ(k), k≠0. δ tem média zero na caixa periódica. R gaussiano comóvel: exp(−k²R²/2). φ comprimento², U comprimento²/tempo², S e δ adimensionais. Usar mesmos filtros e tratamento Nyquist; odd grid ou remoção simétrica de planos Nyquist para derivadas espectrais.
MC-09: Q=3/2 S:S=1/2 Σ_{i<j}(λ_i−λ_j)², equivalente ao q² de literatura; não inédito.
MC-10: E_hatij ≈ (3/2) Ωm(H/c)² S_ij; W≈12Ωm²(H/c)^4 Q, sob campo fraco escalar sub-horizonte, tensão anisotrópica desprezível, B desprezível. E m⁻², W m⁻⁴. O crescimento de Q não implica crescimento de W físico.
MC-11: P:P=2/3; Parseval implica <Q>=<δ²> para volume completo periódico, filtro comum, média zero. Não generalizar a máscaras ou pesos.
MC-12: δ=δint+δext; S=Sint+Sext; Q=Qint+Qext+3 Sint:Sext=Qint+Qext+2√(Qint Qext) CIE, CIE=Sint:Sext/(||Sint|| ||Sext||), se não nulos. Separação depende de centro, raio, filtro, fronteiras e ordem de suavização; não é separação causal.
MC-13: K=[S^r,S^R]; j_i^proxy=ε_ijk K_jk/2; ||K||F²=2|j|². Comutador nulo para tensores com base própria comum, inclusive degenerados. TTT linear físico depende do tensor de inércia e maré; j_proxy não é momento angular físico. J_i ∝ a² Ddot ε_ijk T_jl I_lk, sinal depende da convenção de I e T.
MC-14: M_L(a,ai;R)=<S_R(x(q,a),a):S_R(x(q,ai),ai)>_q / sqrt(<S_R:S_R>_q,a <S_R:S_R>_q,ai). Mesmos IDs e pesos, eixos comóveis comuns. Não nulos; −1≤M≤1 por Cauchy-Schwarz. A correlação não é informação mútua, entropia ou memória constitutiva. Para comparações covariantes em pontos distintos, especificar transporte de bases e caminho; não extrapolar a implementação newtoniana.
MC-15: M_E=1 exatamente no modo crescente linear de escala independente e coordenadas fixas. M_L=1 na ordem linear consistente; amostragem deslocada introduz termos de ordem superior.
MC-16: (3/2)<S(a):S(ai)>=<δ(a)δ(ai)> por Parseval; M_E é exatamente a correlação não centrada da densidade de média zero no volume periódico, filtros iguais. Não vale automaticamente em máscara ou média lagrangiana. Necessidade de comparação com baselines de densidade e estatísticas conhecidas.
MC-17: ds²=−(1+2Ψ/c²)c²dt²+a²(1−2Φ/c²)dx²; Ψ governa aceleração não relativística, Φ+Ψ lente. Em RG escalar com tensão anisotrópica desprezível Φ=Ψ≈U. Lentes são integrais na linha de visada e não medidas locais de Weyl. κ≈(1/2c²)∫_0^χs dχ χ(χs−χ)/χs ∇_⊥²(Φ+Ψ), Born, plano FLRW, fontes em χs, gradiente comóvel. Dinâmica, lentes e geometria de fundo com seleção, covariância e modelos de viés. Reconstituições que impõem Poisson não testam Poisson independentemente.

## Verificação, protocolo e decisões
Checks sintéticos em malha periódica 17³, seed 20261209: oito identidades testadas com tolerância absoluta 1e−12; ver checks.csv. Não são evidência observacional. 
Gênese 02: salvar IDs/posições das mesmas partículas em cada época, campos δ_R e S_R (R=8/16 Mpc/h inicialmente), mesma base e mesmos pesos. Comparar M_E com correlação de δ, M_L com crescimento linear e Zel'dovich, correlação escalar lagrangiana e orientação local por elemento (não confundir média de razões com razão de médias). Controle por permutações/blocos e múltiplas sementes, resolução, caixa e passo. Não comparar estimativas de memória em dados BORG/CF4 de época única como medida temporal. MaNGA/ELUCID é comparação de torque reconstruído e rotação projetada, não medida direta de M_L. Acompanhamento lagrangiano pode exigir reexecutar a simulação se snapshots não contiverem trajetórias. 
TRME: função logística histórica não incluída; nenhuma mudança na ação gravitacional. Só reavaliar após discrepância observacional independente, modelo nulo calibrado, controle de seleção/sistemáticos, previsão fora da amostra, definição de estímulo/resposta/unidades, ação ou fechamento consistente, estabilidade e conservação.
Positivo: núcleo convencional comum e identidades auditáveis; negativo: redundância exata de M_E global, ausência de definição física validada de rigidez, ausência de evidência de nova física; inconclusivo: ganho informacional de M_L e descritores locais; conexão com cenários primordiais. Nenhuma nova execução cosmológica/empírica nesta consolidação; equações históricas completas não reauditadas.

## Referências
Ellis e van Elst, Cosmological models (1998/1999), https://arxiv.org/abs/gr-qc/9812046.
Paranjape et al. (2018), https://arxiv.org/abs/1706.09906; Analytical halo models of cosmic tidal fields (2021), https://academic.oup.com/mnras/article/502/4/5210/6134740.
The cosmic web connection to the dark matter halo distribution through gravity (2022), https://academic.oup.com/mnras/article/512/2/2245/6547008.
Wittman (2018), https://doi.org/10.1093/oso/9780199658633.003.0011.
Kugel e van de Weygaert, https://arxiv.org/abs/2407.16489.
Sheng et al., dados v2 https://zenodo.org/records/20263913 (referência da Memória 01/02).
