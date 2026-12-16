# Marco 46B.1 — Protocolo CPC-05A congelado

**Estado: VERSÃO CONGELADA em 13/12/2026**, com aprovação de Isaías Balthazar da Silva aos padrões das oito decisões. **Nenhum teste confirmatório foi executado e nenhum dado novo foi consultado para fechar critérios.** Este documento transforma a direção analítica CPC-05A dos Marcos 43/45 em protocolo experimental pré-registrado, herdando os critérios já fechados no pré-registro CPC-05 de 12/12/2026 e incorporando as oito decisões aprovadas (seção 4.2). Mudança posterior em qualquer critério, grade, métrica, comparador ou regra de abertura rebaixa o ciclo a exploratório (alerta nível 1, no máximo) e exige novo congelamento. Se um padrão congelado não puder ser cumprido com o acervo inventariado, o ciclo rebaixa para exploratório em vez de trocar o padrão em silêncio.

**Notação aceita (12/12/2026):** μ(z) = módulo de distância; **M_L** só para a magnitude normalizada do torque de maré Lagrangeano; S_ij tensor simétrico sem traço; s_Q escalar associado a Q; Ω_ij componente antissimétrica/orientação; α sempre com subscrito (α_fs, α_E, α_Z); Z sempre com subscrito de origem.

---

## 1. Pergunta e hipótese falsificável

**Pergunta (Marco 45, via plano 46B):** a história da organização tensorial da matéria possui capacidade preditiva adicional em relação aos descritores convencionais de seu estado presente?

**Hipótese discriminante H1:** um preditor que inclui a história tensorial — resumida por M_L = C_amp·C_forma entre épocas/escalas, com C_amp e C_forma separados — prevê o estado tensorial presente (ou um proxy declarado dele) **melhor, fora da amostra**, do que o melhor comparador convencional construído apenas com descritores do estado presente e com a teoria perturbativa padrão, por uma margem de resíduo estruturado **ΔM_L ≥ 0,05** (faixa esperada 0,03–0,08).

**Hipótese nula H0:** todo o ganho aparente é explicado pelos comparadores convencionais (CPC-04 + torque de maré padrão ΛCDM + relações perturbativas entre densidade, anisotropia e divergência de velocidade); o resíduo fora da amostra é < 0,02 ou < 3σ, caso em que o CPC-05 é aposentado como ganho específico e o CPC-10 permanece suspenso.

A hipótese **não** é "alinhamento existe" — a teoria linear de torque de maré já descreve persistência e dependência de separação. O objeto do teste é exclusivamente o **resíduo estruturado**: ganho preditivo específico, fora da amostra, sobre o baseline convencional congelado.

### 1.1 Equações e definições operacionais

Tensor de maré sem traço a partir do contraste de densidade δ (MC-07/MC-08, forma de Fourier):

```
S_ij = (∂_i∂_j ∇⁻² − I_ij/3) δ        ⇔        S_ij(k) = (k_i k_j/k² − I_ij/3) δ(k)
```

- Operacionalmente: δ é o campo de densidade suavizado em escala R declarada; ∇⁻² é aplicado em Fourier com convenção de sinal e normalização registradas no código (46B.2); S_ij é simétrico e sem traço por construção — traço numericamente nulo é teste de identidade obrigatório.
- Autovalores λ_1 ≥ λ_2 ≥ λ_3 de S_ij, com λ_1+λ_2+λ_3 = 0.

Invariante quadrático de anisotropia (MC-09):

```
Q = (3/2) S_ij S_ij = (1/2) Σ_{i<j} (λ_i − λ_j)² ≥ 0
```

- Q é escalar de magnitude da anisotropia local; s_Q denota qualquer escalar derivado de Q usado como descritor, sempre distinguido de S_ij.

Persistência tensorial entre dois conjuntos pareados de tensores X (referência: época/escala anterior) e Y (comparação: presente), com pesos w declarados (Marco 45):

```
M_L     = Σ w (X:Y) / √( Σ w (X:X) · Σ w (Y:Y) )          ∈ [−1, 1]
C_amp   = Σ w ‖X‖‖Y‖ / √( Σ w‖X‖² · Σ w‖Y‖² )            (coerência de amplitudes)
C_forma = Σ w (X:Y) / Σ w ‖X‖‖Y‖                           (coerência de forma/orientação)
M_L = C_amp · C_forma                                        (identidade exata)
```

- X:Y é a contração completa; ‖X‖ = √(X:X). Norma ou sobreposição nula torna o fator correspondente indefinido — tratamento (exclusão pareada, nunca imputação silenciosa) registrado no código.
- A fatoração é **identidade auditável, não evidência de nova física**: seu valor é decompor por que M_L cai — perda de amplitude ou perda de forma. O teste investiga separadamente magnitude (Q, C_amp), configuração tensorial (λ_i), orientação (autovetores, C_forma, Ω_ij quando aplicável) e evolução temporal (dependência em z/a e em R).
- M_L sintético do Studio **nunca** é dado; serve só para testes de identidade do código.

## 2. Observáveis, descritores convencionais e modelo nulo

### 2.1 Alvo e proxies declarados

- **Alvo primário (simulação):** estado tensorial presente Y = S_ij(z_alvo, R) e seus descritores (Q, λ_i, autovetores), previsto a partir de épocas anteriores.
- **Proxy observacional declarado (fase posterior, fora do primeiro ciclo):** reconstrução de campo de maré + spins/alinhamentos. MaNGA/ELUCID **não** é medida direta de M_L; só entra como rota indireta declarada, com a cadeia M_L → observável escrita antes do uso.
- **Proxy rejeitado:** M_L de tensores sintéticos do Studio como evidência; qualquer descritor cuja definição dependa do alvo (vazamento).

### 2.2 Descritores convencionais do estado presente (o que H1 precisa superar)

O comparador "presente" usa apenas informação da época alvo e relações convencionais:

1. δ presente suavizado (várias escalas R declaradas) e seus invariantes locais;
2. S_ij presente reconstruído de δ presente — que, por construção, já contém a anisotropia instantânea;
3. divergência de velocidade θ = ∇·v presente e, quando disponível, o tensor de cisalhamento de velocidade;
4. descritores de ambiente derivados só do presente: classificação de teia (void/sheet/filament/node) e distância a filamento/nó quando derivável do presente; massa só se for massa presente da célula/região, declarada como tal (massa de halo com seleção fica para análise secundária). **Não entram** histórico de fusões, idade de formação nem qualquer descritor que use época anterior — isso é história, e colocá-lo no “presente” apagaria justamente o que o teste mede (decisão 5);
5. baseline CPC-04 (previsão cinemática convencional) + torque de maré padrão ΛCDM, com saneamentos 40/42A, seleção e covariância auditadas.

### 2.3 Modelo nulo com teoria perturbativa

O nulo **inclui** as relações convencionais, para não classificar consequência conhecida da gravitação como descoberta PVGU:

- **Ordem linear:** θ ≈ −aH f δ (f = taxa de crescimento), e S_ij linearmente determinado por δ via o projetor sem traço — logo, em regime linear, "história" não acrescenta nada além do presente, e o teste só tem sentido onde o regime não linear e a evolução temporal importam.
- **Ordem não linear (SPT/EFT quando aplicável):** relações entre δ, anisotropia (S_ij, Q) e θ com kernels perturbativos padrão e, se usados, parâmetros de viés/contra-termos ajustados **só** na parte de ajuste.
- **Evolução temporal convencional:** crescimento controlado por Ω_m(a) (MC-11: δ'' + Hδ' − (3/2)Ω_m H²δ = 0, τ = ln a) e fundo ΛCDM (MC-12). Desvio sistemático em relação a essa evolução é o que discriminaria — não a evolução em si.
- **Nulos estatísticos:** embaralhamento de pareamento X↔Y, rotação aleatória de autovetores, troca de épocas (história falsa), e catálogos sintéticos ΛCDM sem termo PVGU (o CPC-06 já mostrou M_L alto, R8≈0,8755 e R16≈0,9534, em caixas PM ΛCDM convencionais — persistência alta é esperada também sem PVGU).

Regra de leitura: CPC-04 + CPC-06 são compatibilidades parciais e **não se somam** como evidência independente de CPC-05A.

## 3. Desenho experimental

1. **História vs. presente:** para cada célula de grade suavizada, X = tensores de épocas anteriores declaradas (z_hist, R_hist) e Y = estado presente. Dois preditores competem no mesmo alvo: (A) só presente + nulo perturbativo; (B) presente + história (M_L, C_amp, C_forma e descritores temporais). O estimando é o ganho fora da amostra de B sobre A, expresso como resíduo estruturado ΔM_L.
2. **Ordem das fontes:** primeiro o **acervo próprio** (caixas PM e pacotes já existentes do projeto), para depurar método sem queimar a referência externa. **Quijote Simulations** (posições, velocidades e IDs em várias épocas) fica como **referência externa reservada**: só é aberta depois do congelamento completo, como validação numérica externa. Quijote é simulação cosmológica convencional — testa metodologia, não é observação do universo nem confirmação de nova física.
3. **Unidade e divisão ajuste/holdout (decisão 1):** célula de grade suavizada como unidade de análise; 70% ajuste / 30% holdout, herdado do pré-registro, com divisão por **bloco espacial** (ou por caixa, se houver caixas independentes suficientes), nunca por célula vizinha. Partição gerada por semente fixa registrada, com hash da lista de blocos publicado no manifesto do ciclo antes de qualquer abertura do holdout. O holdout é **intocado** até critérios, código e comparadores estarem congelados e versionados.
4. **Escalas e épocas (decisão 2):** família primária com **4 comparações**: R ∈ {8, 16} (mesmas unidades do CPC-06), z_alvo = 0, z_hist ∈ {0,5; 1,0}. Secundário/exploratório, fora da alegação: R = 4 e z_hist = 2,0. Cada célula da grade primária é uma comparação contada no controle de múltiplas comparações (seção 5).
5. **Congelamento:** protocolo + código + lista de comparadores + partição recebem hash e registro (GitHub/Drive) antes da abertura do holdout e antes de qualquer acesso ao Quijote. Mudança posterior rebaixa o ciclo a exploratório.

## 4. Critérios congelados e oito decisões

### 4.1 Herdados do pré-registro CPC-05 (12/12/2026, aceitos por Isaías)

- Amplitude prevista: **ΔM_L ≥ 0,05** fora da amostra, faixa 0,03–0,08.
- Aposentadoria: resíduo **< 0,02 ou < 3σ** no holdout aposenta o CPC-05 como ganho específico; CPC-10 permanece suspenso.
- Limiares: **3σ** indício, **5σ** alegação (padrão dos marcos 40/42A), com σ incluindo covariância auditada, não só erro de Poisson.
- C_amp e C_forma reportados **separados**; anomalia de forma, de amplitude ou de ambas deve ser distinguida no veredito.
- Holdout de 30% intocado; publicação do nulo com o mesmo destaque do sinal (results.json e blog), como SPIN-42B e Bullet.
- Baseline CPC-04 + torque padrão ΛCDM, saneamentos 40/42A aplicados.

### 4.2 Oito decisões aprovadas por Isaías em 13/12/2026 (congeladas)

Princípio: comparador convencional forte, família primária pequena e nenhum vazamento de história para dentro do “presente”.

1. **Unidade de análise e divisão:** célula de grade suavizada; divisão 70/30 por bloco espacial (ou por caixa, se houver caixas independentes suficientes), nunca por célula vizinha; semente fixa registrada e hash da lista de blocos no manifesto antes da abertura do holdout.
2. **Grade de escalas e épocas:** família primária com 4 comparações, R ∈ {8, 16}, z_alvo = 0, z_hist ∈ {0,5; 1,0}; secundário/exploratório fora da alegação: R = 4 e z_hist = 2,0. Épocas casam com os snapshots padrão do Quijote (z = 0; 0,5; 1; 2; 3).
3. **Métrica primária única:** ΔM_L residual médio ponderado fora da amostra (preditor com história − preditor só-presente), nos mesmos pesos e na mesma partição. Ganho em R², erro por autovalor e erro de orientação são só secundários.
4. **Pesos e normas nulas:** w = 1 (uniforme) na primária; norma nula em X ou Y ⇒ exclusão pareada, com fração excluída reportada por célula da grade; ponderação por volume/amplitude só como sensibilidade secundária.
5. **Descritores de ambiente no comparador presente:** entram δ presente nas escalas da grade, S_ij presente e seus λ_i, θ = ∇·v presente (e cisalhamento de velocidade se o acervo tiver) e classificação de teia presente derivada só do presente. Não entram histórico de fusões, idade de formação nem descritor de época anterior. Massa só se presente da célula/região e declarada; massa de halo com seleção é secundária.
6. **Subconjunto Quijote reservado:** só cosmologia fiducial ΛCDM, resolução fiducial, poucas realizações independentes (número fechado no manifesto antes da abertura, pelo menor conjunto que dê covariância por bloco), snapshots z ∈ {0; 0,5; 1} na primária e z = 2 só na secundária. Sem varrer o hiperplano de cosmologias neste ciclo. Abertura só depois do congelamento completo (protocolo + código + partição + comparadores, com hash), com acesso logado.
7. **Papel do Quijote:** primeiro ciclo confirmatório só no acervo próprio; Quijote como segundo ciclo/validação externa do mesmo protocolo congelado, sem reajuste de critério entre os dois. Se o acervo próprio não sustentar a grade primária no inventário, não se promove o Quijote a substituto em silêncio: registra-se a limitação e Isaías decide um novo congelamento.
8. **Parada por custo e reabertura:** teto de computação/armazenamento declarado no manifesto antes da execução confirmatória; estourar o teto para o ciclo como inconclusivo por custo, nunca como sinal nem como nulo. Ciclo aposentado (resíduo < 0,02 ou < 3σ) só reabre com novo pré-registro e autorização expressa de Isaías, citando o resultado anterior na abertura do novo.

## 5. Controles adversariais, múltiplas comparações, nulo e alertas

- **Controles adversariais obrigatórios:** nulos de embaralhamento/rotação/troca de época; história falsa (X de outra caixa/região); alvo embaralhado; simulação ΛCDM sem termo adicional processada pelo mesmo pipeline; teste de vazamento (nenhum descritor pode conter Y); sensibilidade a máscara/seleção (lição do saneamento 42A: vazamento de máscara inflou CPC-04).
- **Múltiplas comparações:** família primária declarada (grade × métrica primária) com correção (Bonferroni ou FDR, escolha registrada); resultados fora da família são exploratórios e rotulados como tal. Contagem de tentativas — incluindo execuções descartadas — registrada no arquivo do ciclo.
- **Incertezas:** covariância entre elementos e entre escalas estimada por blocos/jackknife sobre unidades independentes; σ do veredito vem dessa covariância.
- **Publicação do nulo:** qualquer desfecho — sinal, indício ou aposentadoria — entra no registro científico (Drive/GitHub) e, após revisão de Isaías, no results.json/blog com o mesmo destaque. Negativo delimitado é resultado, como SPIN-42B.
- **Níveis de alerta aplicáveis a este ciclo:** 0 (novos dados/publicações), 1 (exploratório, controles insuficientes), 2 (candidato que resistiu aos controles preliminares), 3 (só com critérios adversariais pré-definidos satisfeitos **e** reprodução computacional independente do pipeline). **Nível 4 nunca é declarado pelo software**; exige reprodução e avaliação externas. Nenhum alerta acima de 1 pode sair de execução não congelada.

## 6. Especificação mínima: Data Engine seletivo e Mathematical Core executável

### 6.1 Data Engine mínimo para este experimento (46B.3)

Orientado pelo protocolo, não genérico. Deve apenas:

1. Inventariar o acervo próprio utilizável (caixas PM, pacotes CPC) com proveniência, hash SHA-256, época, escala, cosmologia e licença/origem de cada item; itens sem proveniência completa ficam fora do ciclo confirmatório.
2. Adquirir sob demanda só o que o desenho pede: campos δ/v ou partículas agregáveis nas épocas e escalas da grade; registrar URL/fonte, data, versão e hash de cada aquisição. Quijote só após o congelamento, no subconjunto reservado.
3. Verificar integridade (hash, contagem, épocas, unidades, convenção de Fourier) e separar rigidamente simulação de observação em todo registro.
4. Materializar a partição 70/30 registrada, com holdout lacrado (acesso logado; abertura só pelo passo de veredito).
5. Emitir manifesto do ciclo: fontes, hashes, partição, grade, versões de código — suficiente para reprodução independente.

Fora de escopo deste ciclo: monitoramento genérico de observatórios, aquisição indiscriminada, qualquer fonte não exigida pelo desenho.

### 6.2 Mathematical Core executável (46B.2) e testes de identidade

Módulo pequeno, testado, sem dependência do Studio:

- Operadores: S_ij a partir de δ (Fourier e, se necessário, diferenças finitas), Q, λ_i/autovetores, M_L/C_amp/C_forma com pesos, descritores de ambiente declarados, comparadores do nulo (linear e perturbativo).
- **Testes de identidade obrigatórios** (tolerância numérica registrada):
  1. tr(S_ij) = 0 e S_ij = S_ji;
  2. Q = (3/2)S:S = (1/2)Σ(λ_i−λ_j)² ≥ 0, Σλ_i = 0;
  3. |M_L − C_amp·C_forma| ≈ 0 em casos aleatórios e extremos;
  4. M_L ∈ [−1,1]; X = Y ⇒ M_L = 1; X ⊥ Y ⇒ M_L = 0;
  5. invariância de M_L, C_amp e C_forma a reescala positiva global de X ou Y (corrigido em 13/12/2026, antes do congelamento: nenhum dos três captura reescala global; C_amp mede o desencontro do padrão relativo de normas entre elementos e vale 1 sse os vetores de normas são proporcionais);
  6. modo único de Fourier: S_ij proporcional ao projetor sem traço de k̂ (nota do MC-08);
  7. nulos sintéticos: pareamento embaralhado ⇒ M_L ≈ 0 dentro do erro esperado;
  8. reprodução dos números de referência do CPC-06 nas caixas do acervo, dentro da tolerância declarada, antes de qualquer uso confirmatório.
- Cada execução registra: versão do código (commit), parâmetros, grade, partição, hashes de entrada e saída, e o nível de alerta máximo permitido para aquele estado de congelamento.

---

**Resumo do estado:** CPC-05A está **congelado em 13/12/2026** como teste de ganho preditivo específico da história tensorial sobre comparadores convencionais fortes, com critérios numéricos herdados, as oito decisões aprovadas incorporadas, Quijote reservado para o segundo ciclo e nulo publicável. Próximos passos sem olhar dado confirmatório: 46B.2 (Mathematical Core executável e 8 testes de identidade, incluindo reproduzir os números do CPC-06) e 46B.3 (inventário seletivo do acervo próprio com proveniência e hash, só o que a grade primária pede).

*Explorar sem a obrigação de descobrir. Ad Astra, per Scientiam.*
