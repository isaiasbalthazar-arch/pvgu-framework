# Impedância de Balthazar — reconciliação e errata Tier 0 (19/12/2026)

Motivação original preservada: hipótese de explicação geométrica alternativa, total ou parcial, aos efeitos gravitacionais atribuídos à matéria escura. Nenhuma equivalência física entre as formulações está demonstrada; este documento registra o estado, não cria lei nova.

## Quatro representações

| Formulação | Forma | Natureza | Pendências |
|---|---|---|---|
| Elástica Tier 0 | Z=√(ρ/K) | Fenomenológica | ρ massa ou energia? Unidades de K e Z; G_eff=G(1+Z) exige Z adimensional |
| Gradientes | Z_g=(∂C/∂x)/(∂ρ/∂x) | Fenomenológica de interface | Singularidade ∂ρ/∂x=0; dependência de direção/coordenada |
| CDG-2 histórica | Z(C)=Γ√C/(1+C) | Fenomenológica | C operacional, origem de Γ, ramo C≷1, fonte/causalidade |
| Resposta causal | χ_ijkl(t,t′)=δS_ij(t)/δJ_kl(t′) | Testável em preparação | Relação constitutiva, definição de J, unidades, previsão Δχ falsificável |

## Errata — equação gravitacional Tier 0

Texto histórico (`docs/EQUATIONS.md` v1.0): ∇·g = −4πGρ + ∇Z.

**Erro:** ∇·g é escalar; ∇Z é vetor. A soma é tensorialmente inválida. Também não estão declaradas as unidades de ρ (massa × energia), Z e do termo adicional.

**Correção registrada, sem nova lei:** uma forma dimensionalmente consistente exigiria um escalar-fonte independente, ∇·g = −4πGρ_m + S_Z, com S_Z em s⁻² derivado de lei física própria — derivação que **não existe** hoje. Substituir ∇Z por laplaciano ou divergência apenas para fechar a álgebra modificaria a hipótese sem fundamentação e está expressamente **não adotado**.

Estado: equação histórica preservada com errata; qualquer uso quantitativo anterior que dela dependa deve ser reexaminado antes de citação como resultado.
