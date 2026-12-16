# PVGU — R7 | Pacote de autorização exclusiva da caixa de validação S01

**Estado: PREPARADO em 16/12/2026 para decisão de Isaías Balthazar da
Silva. Nenhuma caixa executada, nenhuma custódia/semente acessada,
nenhum permit emitido. Gate confirmatório segue BLOCKED, 0 caixas.**

## 1. Base verificada

- Compromissos públicos reais do R6 registrados, SHA-256 do arquivo
  `f051aa468065322296ff8d2db0e20e9b52aeeb4981a30689c86027bec7d2852a`
  (conferido programaticamente em `montar_ancora_r7.py`).
- Papéis: S01 validação fora da alegação; S02–S04 confirmatórias.
  Compromissos e etiquetas de unicidade SIG distintos nas 4 unidades.
- Adaptador R6 ↔ SIG aprovado formalmente por Isaías em 16/12/2026;
  integração operacional verificada em descartável 28/28.
- SIG v0.10.1 RC congelado `8a4f03c8…5288b`, idêntico na cópia
  operacional; R5 recongelado aprovado; bandas R4 aprovadas.

## 2. O que este pacote ancora (por hash)

- **Entrypoint real** `entrypoint_r7_s01.py`: recebe do Executor
  `seed = master_hex` (256 bits) da unidade autorizada, deriva a
  semente numérica R5 pelo algoritmo congelado do adaptador, recusa
  qualquer unidade ≠ S01, exige definição/configuração idênticas às
  congeladas (600 Mpc/h, 256³, 100 passos KDK, z = 1/0,5/0, M_L por
  IDs, Nyquist zerado, T_CMB 2,725 K), chama `generate_box` do R5 com
  `label=S01, purpose=validation, acknowledge_cycle_seed=True`, sela as
  saídas por SHA-256 antes de qualquer leitura analítica e só então
  roda os diagnósticos fechados. Resultado sem master, nonce ou
  semente literal. Testes descartáveis 4/4 (derivação, recusa
  S02–S04, recusa de grade reduzida no modo real, selagem e geração
  única em grade sintética reduzida).
- **Código**: 7 artefatos em `code_hashes` (entrypoint + pacote
  `pvgu_r5` congelado).
- **Dados por unidade**: `dados/input-S01..S04.json` com conteúdo
  distinto (C04); só S01 tem escopo de autorização, S02–S04 marcadas
  não autorizadas e bloqueadas pela elegibilidade do Broker até a
  aprovação da validação.
- **Ambiente científico** (`ambiente-cientifico.json`,
  `environment_hash 45caf3a1…98d93`): Python 3.12.3, numpy 2.3.5 do
  venv pinado homologado, hashes do executável, do numpy, do SIG, do
  entrypoint e de todo o código. Qualquer troca de ambiente muda o
  hash e exige nova âncora.
- **Critérios** (`criteria_hash 14ecf422…c4077ba`): bandas P(k) do
  adendo §4.1 com estimador primário R5, crescimento/f §4.2,
  conservação §4.3, Zel'dovich §4.5, convergência §4.4 e teste 8''
  nas bandas R4 com ordenações. Nada é ajustável após ver a S01.
- **Compromissos** (`commitments_hash 6455434e…d9b976`): bloco
  `sig_adapter` real do arquivo público R6, sem alteração.

Rascunho completo em `ancora-r7-rascunho.json` (reproduzível por
`montar_ancora_r7.py`).

## 3. Bloqueio honesto que a decisão precisa resolver

O SIG v0.10.1 RC congelado **não executa caixa científica real**:
`validate_anchor` exige `mode = SYNTHETIC_ONLY`; o perfil de ambiente
é `synthetic-no-external-dependencies`; o worker roda `-I -S -B`
(sem numpy), com timeout curto (padrão 30 s) e resultado ≤ 4 MB.
A caixa S01 real exige numpy, ~1 h de cálculo (estimativa §5) e
~420 MB de saídas seladas. Portanto a autorização R7 precisa escolher
a rota operacional — nenhuma delas pode ser tomada pelo assistente:

- **Rota A (recomendada): extensão operacional SIG de perfil
  científico**, derivada do congelado sem alterar suas garantias
  (âncora, Broker, permit assinado de uso único, Executor valida
  compromisso+etiqueta antes do consumo, ledger, preservação do
  resultado independente do conteúdo), mudando apenas o que o perfil
  sintético veda: `mode` científico, worker com numpy do venv pinado,
  timeout e limite de resultado compatíveis, `environment_hash`
  científico. Exige auditoria adversarial e homologação delimitada
  por Isaías **antes** da execução, como foi com o SIG. O congelado
  v0.10.1 RC permanece intacto como autoridade do perfil sintético.
- **Rota B: execução fora do Executor SIG**, com o SIG apenas como
  gate documental/ledger. Enfraquece a garantia central (permit
  consumido antes do worker, snapshot ancorado, resultado registrado
  pelo próprio executor). Só com exceção formal registrada e ciência
  da perda de garantia. Não recomendada.
- **Rota C: não autorizar agora.** R6 permanece registrado, gate
  BLOCKED, exploração liberada. Sem custo científico: S01 não perde
  validade por esperar.

## 4. Condições da execução (qualquer rota)

1. Autorização **exclusiva da S01**, fora da alegação. S02–S04
   permanecem bloqueadas; nenhum ΔM_L confirmatório, nenhum holdout,
   nenhuma leitura do alvo do teste.
2. Chaves Ed25519 de autoridade e emissor distintas, geradas e
   custodiadas fora do ambiente de execução; transições
   administrativas assinadas pela autoridade (pré-registro →
   autorização de validação), permit de uso único emitido pelo
   Broker com validade ≤ 24 h, revogável em incidente.
3. **Extração mínima da custódia**: no momento da execução, Isaías
   extrai da custódia privada somente `master_hex` e `sig_nonce_hex`
   da S01 e os apresenta ao Executor pelo canal que ele aprovar.
   S02–S04 nunca saem da custódia nesta etapa. Master/nonce não são
   persistidos em ledger, resultado ou manifesto (o Executor recusa
   resultado contendo segredo literal). Consumida a S01, sua semente
   não é reutilizável; interrupção gera registro `interrupted` e
   exige reconciliação humana — nunca reexecução silenciosa.
4. Geração única em diretório novo (`pvgu-caixas/S01-validacao`),
   selagem por SHA-256 de delta/theta/posições amostradas/IDs nas 3
   épocas antes dos diagnósticos; manifesto selado com hash retornado
   no resultado e registrado no ledger.
5. **Preservação independente do conteúdo**: resultado positivo,
   negativo, nulo ou falha de validação é registrado e preservado
   com o mesmo destaque. Falha em qualquer gate = inconclusivo
   técnico, ciclo para, proibido ajustar especificação para entrar
   na banda; correção exige novo congelamento e novas sementes, com
   a tentativa contada publicamente.
6. Convergência do adendo §4.4 (50/200 passos e 128³, mesmas fases,
   ΔM_L 100×200 < 0,01) roda só na S01, com a mesma semente derivada
   dentro do worker — decisão de Isaías se no mesmo permit ou em
   permit subsequente ainda de validação, antes de qualquer
   autorização confirmatória.
7. Alerta máximo nível 3 neste ciclo; nível 4 nunca autônomo.
   Publicação de qualquer resultado só com aval explícito de Isaías.

## 5. Custo estimado (benchmark sintético descartável, venv pinado)

- 32³: 5,3 s · 64³: 40,5 s · 128³: 404 s, pico 645 MB (mesma semente
  sintética descartável, 100 passos, 3 épocas). Extrapolação FFT/PM
  para 256³: **~55–70 min** de cálculo da caixa principal, pico de RAM
  estimado **~4–4,5 GB**. A VM tem ~8 GB e, na medição, só ~0,6 GB
  disponíveis com os demais trabalhos ativos — a execução exige
  preflight de memória, janela sem outro trabalho pesado em paralelo
  e, se necessário, swap/otimização auditada antes do permit.
- Saídas seladas: ~420 MB (delta+theta float32 256³ × 3 épocas +
  posições/IDs amostrados). Disco livre atual ~135 GB.
- Convergência §4.4 adiciona ~2,6× o custo da caixa principal
  (200 passos ≈ 2×, 50 passos ≈ 0,5×, 128³ ≈ 0,1×): total do ciclo
  de validação **~3–4 h**. Teto de custo/tempo a fixar por Isaías;
  parada por custo = inconclusivo, sem penalidade científica.

## 6. Critérios de aprovação da validação (pré-declarados)

| Gate | Critério |
|---|---|
| Definição | `check_definition` PASS campo a campo; divergência = BLOCKED |
| P(k) z=1 | razão média ±5% (k≤0,1), ±10% (0,1<k≤0,2) |
| P(k) z=0 | razão média ±5% (k≤0,05) |
| Crescimento/f | potência vs D(z)² na tolerância do item 1; f via θ ±10% |
| Conservação | contagem exata 256³; \|mean δ\| ≤ 1e-6; periodicidade |
| Zel'dovich | correlação PM×ZA maior em z=1 que em z=0,5 (reportada) |
| Teste 8'' | M_L nas 4 bandas R4 + ordenações R e z_hist |
| Convergência | ΔM_L (100×200 passos) < 0,01 por célula da grade |

Passar **não** reproduz o CPC-06 nem é evidência pró-PVGU: só autoriza
pedir a etapa seguinte (geração das confirmatórias), que continua
exigindo decisão própria de Isaías. Falhar para o ciclo como
inconclusivo técnico.

## 7. Decisão pedida a Isaías

1. Rota operacional: A (extensão SIG científica auditada e
   homologada antes de executar), B (exceção formal fora do Executor)
   ou C (não autorizar agora).
2. Se A ou B: autorizar exclusivamente a S01 nas condições acima,
   fixando teto de tempo/custo e o canal de apresentação do
   master/nonce da S01 no momento da execução.
3. Convergência §4.4 no mesmo permit ou em permit subsequente de
   validação.

*Explorar sem a obrigação de descobrir. Ad Astra, per Scientiam.*
