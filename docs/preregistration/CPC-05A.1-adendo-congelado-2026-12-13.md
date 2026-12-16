# CPC-05A.1 — Adendo congelado: caixas PM próprias

**Estado: CONGELADO em 13/12/2026, com aprovação de Isaías Balthazar da
Silva dos padrões D1–D10. Nenhuma caixa foi gerada, nenhuma semente foi
revelada e nenhum dado confirmatório foi olhado.** Este adendo vale a
partir deste congelamento, anterior à geração de qualquer caixa e a
qualquer leitura de M_L, C_amp ou C_forma das caixas a gerar. Mudança
posterior em especificação, tolerância, banda ou procedimento rebaixa o
ciclo a exploratório, salvo correção de erro documentada antes de
qualquer leitura analítica das caixas, com novo hash e registro no
manifesto.

Ele complementa o protocolo CPC-05A congelado em 13/12/2026
(SHA-256 `0671de0e…f65`), que **não é alterado** por este documento.
Em caso de conflito entre este adendo e o protocolo, vale o protocolo
nos critérios de alegação e vale este adendo apenas na fonte da
matéria-prima do primeiro ciclo e na forma do teste de identidade 8.

---

## 1. Justificativa: por que um adendo é necessário

1. O protocolo congelado manda, na decisão 7, fazer o primeiro ciclo
   confirmatório no acervo próprio e, se o acervo não sustentar a grade
   primária, registrar a limitação e deixar Isaías decidir um novo
   congelamento — sem promover o Quijote a substituto em silêncio.
2. O inventário completo do 46B.3 (marcos CPC-06/42B, 43 e 45 do Drive
   MASTER, 29 arquivos lidos) mostrou que **não existem campos
   pareáveis** δ ou S_ij no acervo: nenhum `.npy`, `.npz` ou `.h5`,
   nenhuma época z declarada para pareamento z_hist → z_alvo. Os
   arquivos são relatórios, tabelas derivadas, protocolos, manifestos e
   código. As três caixas PM ΛCDM de 600 Mpc/h do CPC-06 sobrevivem só
   como números de referência (R8 ≈ 0,8755; R16 ≈ 0,9534), sem campos,
   sementes, cosmologia, resolução ou convenções registradas.
3. Consequência dupla:
   - a grade primária (R ∈ {8, 16}, z_hist ∈ {0,5; 1,0} → z_alvo = 0)
     não se sustenta no acervo como ele existe hoje;
   - o teste de identidade 8, como escrito ("reproduzir os números do
     CPC-06 nas caixas do acervo"), é **impossível de executar**: as
     caixas originais não existem mais como campos. Fingir reprodução
     seria desonesto; ignorar o teste em silêncio, também.
4. Isaías escolheu o caminho A da folha de decisão de 13/12/2026:
   gerar as caixas do primeiro ciclo com o Data Engine do próprio
   projeto, sob especificação fechada e sementes comprometidas por
   hash, mantendo o Quijote lacrado como referência externa do segundo
   ciclo. Este adendo é esse instrumento.

Nada aqui afrouxa critério de alegação. Muda só a fonte da
matéria-prima e a forma de validar o pipeline — por escrito, antes,
com hash novo quando congelado.

## 2. Especificação fechada do gerador PM

Tudo nesta seção é fechado antes da geração. Qualquer desvio na
execução rebaixa o ciclo a exploratório (alerta nível 1, no máximo),
salvo correção de erro documentada antes de qualquer leitura analítica
das caixas, com novo hash e registro no manifesto.

### 2.1 Caixas e épocas

- **Caixas confirmatórias: 3**, independentes (sementes distintas,
  seção 3), cada uma com lado **L = 600 Mpc/h**, periódica.
- **Caixa de validação: 1 adicional**, mesma especificação, semente
  própria comprometida, **excluída do ciclo confirmatório** e usada só
  para validação do gerador e para o teste 8 reformulado (seção 5).
  É nela — nunca nas confirmatórias — que M_L pode ser calculado antes
  do veredito.
- **Grade de partículas e de malha PM: 256³** (16.777.216 partículas;
  célula de 2,34375 Mpc/h). Depósito e interpolação de força por CIC
  (cloud-in-cell), sem deconvolução da janela CIC na dinâmica nem nos
  campos de saída; a janela é levada em conta nas comparações de
  validação (seção 4).
- **Épocas de saída: z = 1,0; 0,5; 0** (a = 0,5; 2/3; 1), exatamente as
  da grade primária. Nenhuma outra época entra na alegação; épocas
  intermediárias de integração não são salvas como campos.
- **Saídas por caixa e época:** campo δ em grade 256³ float32
  (depósito CIC das partículas, δ = ρ/ρ̄ − 1) e campo θ = ∇·v em grade
  256³ float32, obtido por depósito CIC de momento dividido pelo
  depósito CIC de massa onde este é não nulo (células vazias marcadas
  e reportadas; divergência calculada em Fourier, seção 2.5), para o
  descritor θ do comparador presente. Posições/velocidades de
  partículas não são arquivadas como dado do ciclo; a reprodução se dá
  por semente + código congelado (seções 3 e 6).
- Volume estimado: 67 MB por campo; 3 caixas × 3 épocas × 2 campos
  ≈ 1,2 GB, mais a caixa de validação. Dentro do teto de custo a
  declarar no manifesto (decisão 8 do protocolo).

### 2.2 Cosmologia declarada

ΛCDM plano, valores fechados neste adendo (decisão D1 aprovada,
seção 8):

- Ω_m = 0,315; Ω_Λ = 0,685; Ω_k = 0; Ω_r desprezado na dinâmica
  (a partir de z = 49 o efeito é < 0,1% no crescimento);
- h = 0,674; n_s = 0,965; σ_8 = 0,811 (normalização linear em z = 0);
- Ω_b = 0,049 apenas para a função de transferência (seção 2.3); a
  dinâmica é de matéria escura fria de um só fluido, sem bárions,
  neutrinos ou energia escura dinâmica.

Estes valores são **escolha de especificação**, não resultado do
projeto nem parâmetro medido pelo PVGU. Fundo e crescimento seguem
MC-11/MC-12 do protocolo: H²(a) = H₀²[Ω_m a⁻³ + Ω_Λ] e
δ'' + Hδ' − (3/2)Ω_m(a)H²δ = 0 (τ = ln a), com D(a) normalizado
D(1) = 1 e f(a) = d ln D/d ln a.

### 2.3 Espectro inicial e transferência

- Espectro linear em z = 0: P(k) = A k^{n_s} T(k)², com T(k) de
  **Eisenstein & Hu (1998) com bárions** (implementação e versão
  registradas no manifesto; decisão D2 aprovada). A é fixado
  por σ_8 = 0,811 com janela top-hat de 8 Mpc/h sobre o P(k) linear.
- Em z_init, P(k, z_init) = D(z_init)² P(k, 0). Campo gaussiano
  hermitiano: amplitudes de Rayleigh e fases uniformes sorteadas da
  semente da caixa (sem fixação de amplitude — a variância entre
  realizações faz parte do desenho e da covariância por bloco).
  Modo k = 0 nulo (δ médio zero por construção).
- **z_init = 49** (a = 0,02). Deslocamentos de Zel'dovich:
  x = q + Ψ(q), Ψ(k) = i k δ(k, z_init)/k² na convenção da seção 2.5,
  com q em grade regular 256³; velocidades peculiares consistentes,
  v = a² ẋ = a H f Ψ avaliadas em z_init. (2LPT fica fora: com
  z_init = 49 e R ≥ 8 Mpc/h, o erro de transiente de Zel'dovich nas
  escalas da grade é subdominante; a validação da seção 4 o mede em
  vez de presumir. Decisão D3 aprovada.)

### 2.4 Integrador e força

- Particle-mesh clássico: depósito CIC → Poisson em Fourier →
  força na malha → interpolação CIC às partículas. Função de Green
  discreta fechada: Φ(k) = −δ(k)/k² para k ≠ 0 e Φ(0) = 0, com
  k comóvel em h/Mpc e gradiente espectral exato (i k), sem
  diferenciação finita da força. Equação de movimento comóvel
  padrão, ẍ + 2Hẋ = −∇Φ/a² com ∇²Φ = (3/2)Ω_m H₀² δ/a, integrada
  na forma equivalente em variável a declarada no código.
- **Integrador leapfrog kick-drift-kick em a, 100 passos uniformes em
  a** de a = 0,02 a a = 1, com saídas interpoladas exatamente nos
  a de saída por passo parcial fechado no código (nenhum ajuste de
  passo adaptativo). Convergência em número de passos é medida na
  caixa de validação (seção 4), não presumida.
- Precisão: posições/velocidades em float32 com acumulação de força
  em float64 na malha; FFT em float64. Biblioteca, versão e número de
  threads registrados; resultado não pode depender de threads além de
  arredondamento documentado (depósito CIC determinístico: ordenação
  fixa ou soma em ordem declarada).
- Benchmark de viabilidade já medido nesta máquina (13/12/2026,
  dados sintéticos): FFT 256³ ≈ 1 s, depósito CIC de 16,7 milhões de
  partículas ≈ 2,8 s/passo em 1 thread; 100 passos são minutos por
  caixa. Viabilidade não é validade: quem valida é a seção 4.

### 2.5 Convenções de Fourier e de suavização

- Mesma convenção do Core 46B.2: S_ij(k) = (k̂_i k̂_j − δ_ij/3) δ(k),
  modo k = 0 zerado, campo periódico. FFT numpy sem normalização
  adicional declarada no código; toda quantidade física carrega
  unidade no manifesto (Mpc/h, h/Mpc).
- **R ∈ {8, 16} é interpretado como σ gaussiano em Mpc/h**
  (suavização exp(−k²R²/2)), mesma unidade declarada no CPC-06.
  Em células: R = 8 → 3,41 células; R = 16 → 6,83 células — bem acima
  da célula de 2,34 Mpc/h, de modo que a janela CIC é correção menor
  e conhecida. Se a leitura histórica de R no CPC-06 era outra
  (top-hat, FWHM), isso entra na incerteza do teste 8 reformulado,
  não numa redefinição silenciosa da grade (decisão D4 aprovada).
- A conversão R físico → células é do Data Engine e fica registrada
  por execução, fechando a lacuna anotada no README do Core 46B.2.

### 2.6 Estatuto científico das caixas

Caixas PM próprias são **simulação ΛCDM convencional com dinâmica
aproximada**, o mesmo estatuto que o protocolo atribui ao Quijote:
testam metodologia e ganho preditivo dentro dessa dinâmica, não são
observação do universo nem confirmação de nova física. Persistência
tensorial alta nelas é esperada sem PVGU (é a lição do CPC-06). O
objeto do teste continua sendo só o resíduo ΔM_L sobre o comparador
convencional forte.

## 3. Sementes: compromisso por hash e revelação

O risco que esta seção fecha é seleção de realização: gerar várias
caixas e ficar com as que favorecem H1. O procedimento torna a
primeira geração a única geração confirmatória possível.

1. **Antes de gerar:** com este adendo congelado e o código do gerador
   congelado (hash de ambos registrados), Isaías — ou custodiante
   designado por ele, decisão D5 aprovada — gera 4 sementes mestras de
   256 bits por CSPRNG do sistema operacional (uma por caixa, incluindo
   a de validação) e 1 semente de partição do holdout, e publica no
   manifesto do ciclo apenas os compromissos
   `SHA-256("CPC-05A.1" ‖ caixa ‖ semente)`, com data/hora. Os valores
   das sementes **não** aparecem neste adendo nem em documento público
   antes da geração: publicá-los antes permitiria a terceiros (e a
   nós) rodar as caixas em privado e selecionar antes do compromisso.
2. **Entrega:** as sementes são entregues ao executor por canal
   fechado depois do compromisso publicado. O compromisso é
   vinculante e único: um segundo compromisso para a mesma caixa, ou
   regeneração com outra semente, rebaixa o ciclo a exploratório e é
   registrado como tentativa na contagem do protocolo (seção 5 dele).
3. **Geração única:** cada caixa é gerada uma vez, na ordem declarada
   no manifesto. Falha técnica (crash, disco) permite repetir a mesma
   semente com o mesmo código, com o incidente registrado; o hash dos
   campos de saída da repetição tem de conferir com o esperado da
   execução determinística ou a divergência é investigada antes de
   qualquer leitura analítica.
4. **Selagem das saídas:** imediatamente após gerar, SHA-256 de cada
   campo (caixa × época × δ/θ) entra no manifesto, antes de qualquer
   validação ou análise. A partir daí, campo com hash divergente está
   fora do ciclo.
5. **Revelação:** as sementes são reveladas no manifesto **depois** da
   selagem das saídas e **antes** do veredito, para reprodução
   independente completa (semente + código congelado ⇒ mesmos campos,
   bit a bit na mesma plataforma e dentro de arredondamento
   documentado entre plataformas). A semente de partição do holdout
   segue o lacre já desenhado no 46B.3: hash da lista de blocos
   publicado antes da abertura, abertura só no passo de veredito, com
   acesso logado.
6. O que o compromisso prova e o que não prova, dito sem exagero:
   prova que as sementes não foram trocadas depois do compromisso;
   não prova, sozinho, que ninguém rodou caixas privadas antes dele.
   A proteção complementar é processual: especificação e código
   congelados antes das sementes existirem, custódia de Isaías e
   contagem pública de tentativas. É o mesmo padrão de honestidade do
   pré-registro: o selo vale pelo procedimento inteiro, não por um
   hash isolado.

## 4. Validação do gerador (antes de qualquer veredito)

Validação roda na caixa de validação e em diagnósticos permitidos das
confirmatórias que **não** envolvem M_L/C_amp/C_forma nem o alvo do
teste. A lista abaixo é fechada: diagnóstico fora dela, nas caixas
confirmatórias, antes do veredito, rebaixa o ciclo a exploratório.
Falha em qualquer item para o ciclo como inconclusivo técnico (não é
sinal nem nulo) até correção com novo congelamento.

1. **Espectro de potência vs. teoria linear.** P(k) medido de δ
   (subtraído o ruído de disparo 1/n̄ e corrigida a janela CIC) contra
   P_linear(k, z) da seção 2.3: em z = 1,0, razão média dentro de
   ±5% para k ≤ 0,1 h/Mpc e ±10% para 0,1 < k ≤ 0,2 h/Mpc; em z = 0,
   mesma faixa para k ≤ 0,05 h/Mpc (acima disso o não linear manda e
   o desvio é reportado, não julgado). Tolerâncias aprovadas
   (decisão D6) e declaradas antes de gerar.
2. **Crescimento.** Amplitude de P(k) nas escalas lineares entre
   z = 1,0; 0,5; 0 acompanha D(z)² dentro da mesma tolerância do
   item 1; f medido de θ vs. δ em escalas grandes (θ ≈ −aHfδ)
   dentro de ±10% do f(a) teórico.
3. **Conservação e sanidade.** Contagem de partículas exata;
   média de δ nula dentro de 10⁻⁶; momento total inicial nulo e sem
   deriva além de arredondamento; nenhuma partícula fora da caixa
   (periodicidade); fração de células vazias no depósito de momento
   reportada por época.
4. **Convergência.** Na caixa de validação apenas: repetir com 50 e
   200 passos e com malha 128³ (mesmas fases truncadas), e comparar
   P(k), variância de δ suavizado em R = 8/16 e — só nela — M_L entre
   épocas. Critério fechado: variação de M_L da caixa de validação
   entre 100 e 200 passos < 0,01 em cada célula da grade primária;
   se não cumprir, o número de passos do ciclo sobe por novo
   congelamento antes de gerar as confirmatórias — nunca depois de
   ver resultado nelas.
5. **Comparação Zel'dovich.** Evolução puramente Zel'dovich das
   mesmas condições iniciais até z = 1,0 e z = 0,5: correlação de δ
   suavizado (R = 8/16) entre PM e Zel'dovich reportada e maior em
   z = 1,0 que em z = 0,5, como manda a física; em z = 49 a
   reconstrução do deslocamento inicial a partir das posições tem de
   reproduzir Ψ com correlação > 0,999. Isto audita condições
   iniciais e sinal de força, os dois erros que mais silenciosamente
   invertem um resultado.
6. **Testes de identidade 1–7** do Core 46B.2 continuam obrigatórios
   e passando na versão congelada do código, incluindo invariância a
   reescala positiva global e C_amp = 1 sse normas proporcionais.

## 5. Teste 8 reformulado, honestamente

Texto original (protocolo, seção 6.2, item 8): "reprodução dos
números de referência do CPC-06 nas caixas do acervo, dentro da
tolerância declarada, antes de qualquer uso confirmatório."

**Esse teste, como escrito, não pode ser executado** — as caixas do
acervo não existem como campos (seção 1). Este adendo o substitui,
antes de gerar qualquer caixa, pelo seguinte:

> **Teste 8′ (sanidade estatística, caixa de validação):** calcular,
> na caixa de validação gerada sob este adendo, a persistência
> tensorial M_L entre z_hist e z_alvo = 0 nas escalas R = 8 e 16
> Mpc/h, com a definição operacional do protocolo e pesos uniformes,
> para z_hist = 0,5 e z_hist = 1,0. Os valores históricos do CPC-06
> (R8 ≈ 0,8755; R16 ≈ 0,9534) entram como **faixa de sanidade
> documentada**, não como alvo de reprodução: espera-se M_L alto,
> crescente com R e decrescente com o intervalo temporal, na vizinhança
> larga dos valores históricos — banda fechada antes de
> gerar (decisão D7 aprovada): R16 ∈ [0,88; 0,99] e R8 ∈ [0,78; 0,95] para o menor intervalo
> (z_hist = 0,5), com ordenação M_L(R16) > M_L(R8) e
> M_L(z_hist = 0,5) > M_L(z_hist = 1,0) em cada R .

Regras de leitura do teste 8′, fechadas:

- Passar no 8′ **não** é evidência a favor do PVGU nem reproduz o
  CPC-06: só diz que o pipeline novo produz persistência da mesma
  ordem que caixas PM ΛCDM convencionais já produziram — o esperado
  sob H0.
- Falhar no 8′ para o ciclo como inconclusivo técnico e manda
  investigar gerador/convenções. **É proibido ajustar especificação
  para "entrar na banda"** e seguir como confirmatório: qualquer
  ajuste exige novo congelamento e novas sementes comprometidas, com
  a tentativa falha contada publicamente.
- A banda é larga de propósito: sem sementes, cosmologia, resolução,
  épocas exatas e definição de R do CPC-06, uma tolerância estreita
  fingiria uma reprodução que não existe. A honestidade do teste está
  em declarar isso antes, não em acertar o número depois.
- O teste 8′ roda só na caixa de validação. Nas confirmatórias, M_L
  só é calculado pelo pipeline congelado no passo de veredito, com o
  holdout aberto uma única vez.

## 6. O que não muda (intocado)

- Hipótese, pergunta e estimando: ganho fora da amostra do preditor
  com história sobre o só-presente, expresso como ΔM_L residual.
- **Critérios:** ΔM_L ≥ 0,05 (faixa 0,03–0,08); aposentadoria se
  resíduo < 0,02 ou < 3σ no holdout; 3σ indício, 5σ alegação, com σ
  de covariância auditada por blocos; C_amp e C_forma separados no
  veredito; publicação do nulo com o mesmo destaque.
- **Grade primária:** 4 comparações, R ∈ {8, 16}, z_alvo = 0,
  z_hist ∈ {0,5; 1,0}; secundário R = 4 e z_hist = 2,0 fora da
  alegação (z_hist = 2,0 só entra se uma época adicional for gerada
  sob o mesmo congelamento — por padrão, **não** é gerada neste ciclo
  e a secundária fica registrada como não executada).
- **Métrica primária única:** ΔM_L residual médio ponderado fora da
  amostra, pesos uniformes, exclusão pareada de normas nulas com
  fração reportada.
- **Comparador presente:** δ, S_ij e λ_i presentes, θ presente,
  teia presente; sem histórico de fusões, idade de formação ou
  qualquer descritor de época anterior; baseline CPC-04 + torque
  padrão ΛCDM com saneamentos 40/42A. O θ agora vem do campo θ
  gerado (seção 2.1) em vez de reconstrução — mesma definição,
  fonte declarada.
- **Holdout:** 30% intocado, divisão por bloco espacial (decisão fechada: blocos de 150 Mpc/h, 64 por caixa, 192 no total,
  estratificado por caixa, ≈58 blocos de holdout), semente e hash da
  lista de blocos no manifesto antes da abertura, abertura única no
  veredito com acesso logado.
- **Controles adversariais e múltiplas comparações:** os do protocolo,
  incluindo história falsa entre caixas (agora viável entre as 3
  confirmatórias), embaralhamento, rotação, troca de época e
  simulação ΛCDM sem termo adicional — que é, declaradamente, o que
  as próprias caixas são.
- **Quijote lacrado:** referência externa do segundo ciclo, sem
  acesso neste ciclo, sem reajuste de critério entre os dois.
- **Alertas:** máximo nível 3 neste ciclo e só com reprodução
  computacional independente; nível 4 nunca autônomo.
- **Parada por custo:** teto declarado no manifesto antes da geração;
  estourar é inconclusivo por custo, nunca sinal nem nulo.

## 7. O que muda vs. protocolo congelado (resumo)

| Item | Protocolo congelado | Com este adendo |
|---|---|---|
| Fonte do 1º ciclo | Acervo próprio existente | Caixas PM próprias geradas sob especificação fechada (seção 2) — continua sendo acervo próprio, agora produzido pelo Data Engine |
| Teste de identidade 8 | Reproduzir CPC-06 nas caixas do acervo | Impossível como escrito; substituído pelo 8′ de sanidade estatística na caixa de validação (seção 5) |
| Caixas | As que o inventário achasse | 3 confirmatórias + 1 de validação, 600 Mpc/h, 256³ |
| Sementes | Semente de partição registrada | Compromisso por hash de todas as sementes antes de gerar, revelação após selagem (seção 3) |
| θ presente | Se o acervo tiver | Campo θ gerado e arquivado por época |
| Secundária z_hist = 2,0 | Exploratória | Não gerada neste ciclo, registrada como não executada |
| Critérios, grade, métrica, comparador, holdout, Quijote | — | **Intocados** (seção 6) |

## 8. Decisões D1–D10 aprovadas

Isaías aprovou os padrões propostos em 13/12/2026. Ficam decididos:

- **D1 — Cosmologia:** Ω_m = 0,315, Ω_Λ = 0,685, h = 0,674,
  n_s = 0,965, σ_8 = 0,811, Ω_b = 0,049 (seção 2.2).
- **D2 — Função de transferência:** Eisenstein & Hu 1998 com bárions,
  implementação e versão registradas no manifesto (seção 2.3).
- **D3 — Condições iniciais:** Zel'dovich em z_init = 49, sem 2LPT
  neste ciclo (seção 2.3).
- **D4 — Leitura de R:** σ gaussiano em Mpc/h (seção 2.5); a incerteza
  da leitura histórica do CPC-06 entra na banda do teste 8′.
- **D5 — Custódia das sementes:** Isaías gera e compromete as sementes
  por hash e as entrega ao executor por canal fechado (seção 3).
  Nenhum valor de semente consta deste documento.
- **D6 — Tolerâncias de validação:** bandas de P(k), crescimento e
  convergência da seção 4 como escritas.
- **D7 — Banda do teste 8′:** R8 ∈ [0,78; 0,95] e R16 ∈ [0,88; 0,99]
  para z_hist = 0,5, com ordenações obrigatórias (seção 5).
- **D8 — Caixa de validação extra:** aprovada a 4ª caixa excluída do
  confirmatório (seções 2.1, 4 e 5).
- **D9 — Teto de custo:** teto de computação/armazenamento declarado no
  manifesto do ciclo antes da geração; estourar é inconclusivo por
  custo, nunca sinal nem nulo (seção 6).
- **D10 — Registro:** este adendo congelado fica, por ora, em arquivo
  local versionado por hash, como o protocolo CPC-05A, aguardando a
  revisão de Isaías antes de entrar no GitHub ou no Drive.

## 9. Sequência após o congelamento

1. Adendo congelado com SHA-256 em 13/12/2026 (este documento).
2. Código do gerador é escrito e testado **só** com sementes de
   desenvolvimento declaradas descartáveis (nunca as do ciclo), passa
   nos testes 1–7 e na validação da seção 4 em caixa de
   desenvolvimento; código congela com hash.
3. Sementes do ciclo são geradas e comprometidas por hash (seção 3).
4. Geração única das 4 caixas; selagem dos campos por hash.
5. Validação (seção 4) e teste 8′ (seção 5) na caixa de validação;
   diagnósticos permitidos nas confirmatórias.
6. Revelação das sementes; manifesto completo publicado.
7. Só então o pipeline de análise congelado roda e o holdout abre,
   uma vez, no passo de veredito.

*Explorar sem a obrigação de descobrir. Ad Astra, per Scientiam.*
