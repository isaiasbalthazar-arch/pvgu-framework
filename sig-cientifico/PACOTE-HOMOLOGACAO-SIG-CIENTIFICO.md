# PVGU — Extensão operacional SIG de perfil científico (Rota A do R7)

**Estado: PREPARADO em 16/12/2026 para homologação delimitada de Isaías
Balthazar da Silva, após aprovação da Rota A. Nenhuma caixa executada,
nenhuma custódia/semente acessada, nenhum permit emitido. Gate
confirmatório segue BLOCKED, 0 caixas. O SIG v0.10.1 RC congelado
(`8a4f03c8…5288b`) permanece intacto como autoridade do perfil sintético.**

## 1. Arquitetura

A extensão (`sig_sci.py` + `worker_sci.py`) importa o arquivo congelado
somente depois de conferir seu SHA-256 contra o pino homologado; divergência
impede a importação. Não há cópia nem edição do congelado.

**Garantias herdadas intactas do congelado:** âncora com schema fechado e
raiz fixada, Broker, permit Ed25519 de uso único vinculado a root/
environment/código/dados/compromissos, máquina de estados e fases,
elegibilidade S01 antes de S02–S04, ledger com cadeia de hashes +
testemunha separada, intenções bloqueantes cumulativas, recuperação
autenticada, classificação de dependência AC-26, atestado de independência
vinculado ao contexto científico integral, Executor valida compromisso +
etiqueta de unicidade antes do consumo, snapshot de código/dados conferido
por hash e somente-leitura, resultado sem segredo literal, preservação do
resultado independente do conteúdo, interrupção sem reutilização da semente.

A validação da âncora científica roda o validador congelado sobre uma
"sombra" sintética da mesma âncora (todas as garantias originais) e adiciona
o perfil científico fechado; o atestado, quando presente, é conferido
contra o contexto integral científico.

**O que muda (só o que o perfil sintético vedava):** `mode=SCIENTIFIC` com
campo fechado `execution_profile`; worker com numpy do venv pinado em vez de
`-S` sem dependências; timeout/memória/resultado/saídas compatíveis com a
caixa 256³; preflight antes do consumo; isolamento reforçado do worker;
selagem independente das saídas pelo Executor.

## 2. Perfil científico ancorado (`perfil-cientifico.json`)

Hashes medidos do ambiente real, nunca declarados: executável do venv
pinado (caminho não resolvido — resolver o symlink perderia o `pyvenv.cfg`
e importaria o numpy do sistema; achado corrigido e testado), numpy 2.3.5
(`93924ac4…`, confere com o pacote R7), worker, extensão e SIG congelado.
Qualquer troca muda o `environment_hash` (`7061a139…` no rascunho atual) e
exige nova âncora.

| Limite | Valor ancorado | Teto duro da extensão |
|---|---|---|
| Timeout | 21.600 s (6 h) | 21.600 s |
| RSS do worker (polling 0,2 s, kill do grupo) | 6 GiB | 6 GiB |
| Espaço de endereçamento (RLIMIT_AS) | 16 GiB | 16 GiB |
| Memória disponível mínima no preflight | 5 GiB | 7 GiB |
| Resultado JSON | 16 MiB | 16 MiB |
| Saídas seladas | 2 GiB | 2 GiB |
| Threads | 4 | 8 |

Âncora fora dos tetos é recusada mesmo se assinada. Timeout divergente do
perfil é recusado antes do consumo.

## 3. Preflight, isolamento e selagem

- **Preflight antes do consumo** (falha não consome o permit nem a semente):
  hashes de executável/numpy/worker/extensão, importação do numpy pinado,
  memória disponível ≥ 5 GiB, disco livre ≥ saídas + 1 GiB, `output_dir`
  inexistente ou vazio, `outdir` do artefato de dados idêntico ao do perfil.
  Na medição desta preparação a VM tinha ~0,4 GiB disponíveis sob carga: o
  preflight bloquearia corretamente até uma janela sem trabalho pesado.
- **Isolamento do worker:** processo e grupo próprios, `umask 077`,
  rlimits (AS/CPU/FSIZE/NOFILE/CORE=0), ambiente mínimo com threads
  pinadas, audit hook bloqueando rede, subprocesso/exec/spawn/fork e escrita
  fora do `output_dir` ancorado e do tmp do snapshot; leitura restrita a
  snapshot, venv e sistema somente-leitura. Timeout ou RSS acima do teto
  mata o grupo inteiro e registra `interrupted`.
- **Selagem independente:** após o worker, o Executor confere o manifesto
  de selagem do entrypoint por hash, hasheia cada arquivo de saída, soma
  contra o teto e grava hashes/total/duração/RSS de pico no registro do
  ledger, antes do commit terminal.

## 4. Testes adversariais descartáveis: 10/10

`tests/test_sig_sci.py` (chaves/sementes/código sintéticos, diretórios
temporários; medição de memória substituída só no harness):

1. Perfil fora dos tetos, bool como inteiro, flags sintéticas, campo extra,
   mode sintético e vínculo ao congelado divergente: recusados.
2. Fluxo completo com numpy real do venv: emissão exige autorização
   científica explícita, S01 conclui, selagem no ledger, permit não
   reutilizável, S02 bloqueada na fase de validação.
3. Seed/nonce errados: recusados sem consumo; permit segue válido.
4. Preflight de memória insuficiente: recusado sem consumo.
5. Isolamento: rede, subprocesso, escrita fora do output e vazamento da
   semente no resultado → `interrupted`, semente não reutilizável.
6. Manifesto de selagem adulterado → `interrupted`.
7. Timeout divergente recusado antes do consumo; mecanismo de timeout do
   spawn mata worker que dorme além do teto.
8. Atestado de independência vinculado ao contexto científico: trocar
   critérios invalida.
9. Pin do venv preservado (numpy 2.3.5, não o do sistema).
10. Hash do SIG congelado confere com o pino homologado.

## 5. Limites honestos

- **Não é sandbox de SO:** sem namespace/seccomp. O audit hook é defesa em
  profundidade dentro do processo, não fronteira contra código nativo
  malicioso. A garantia é a do SIG: artefatos ancorados por hash, permit de
  uso único consumido antes do worker, resultado registrado pelo Executor.
- RSS é por polling (0,2 s) do processo do worker; pico entre amostras ou
  em filhos (vedados pelo audit hook) pode escapar da medição, limitado
  pelo RLIMIT_AS.
- A extensão não decide ciência: critérios, bandas e leitura seguem os do
  pacote R7; passar na S01 não reproduz o CPC-06 nem é evidência pró-PVGU.

## 6. Pendências para homologação e R7

1. **Homologação delimitada desta extensão por Isaías** (como foi com o
   SIG), nos hashes de `SHA256SUMS.txt`.
2. Chaves Ed25519 reais de autoridade e emissor, distintas e custodiadas
   fora do ambiente de execução; só então `montar_ancora_cientifica.py`
   produz âncora validável e raiz definitiva (rascunho atual não é
   validável, por desenho).
3. Decisões R7 restantes: teto de tempo/custo, canal de apresentação do
   master/nonce da S01 no momento da execução, convergência §4.4 no mesmo
   permit ou em permit subsequente de validação, janela de memória para o
   preflight passar.

*Explorar sem a obrigação de descobrir. Ad Astra, per Scientiam.*
