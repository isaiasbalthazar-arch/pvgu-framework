# PVGU — R6 v2 | Integração operacional do adaptador SIG

Verificação da cadeia completa com dados exclusivamente descartáveis,
respondendo à distinção da auditoria independente: compatibilidade
criptográfica ≠ integração experimental. Nenhuma semente real gerada,
nenhum arquivo de custódia gravado, R5 e SIG congelados intactos
(`sig_v10_1.py` SHA-256 `8a4f03c8…5288b`, idêntico na cópia operacional;
`SHA256SUMS.txt` do R6 v2 confere 6/6; testes R6 v2 originais 10/10).

## Como a cadeia foi exercitada

`test_integracao_operacional.py` (28/28 verificações) usa o SIG v0.10.1 RC
congelado real — âncora, Broker, permit assinado, Executor, worker isolado
e ledger — com compromissos vindos do bloco `sig_adapter` do arquivo
público R6 v2 descartável (gerado só em memória) e o
`entrypoint_adapter_descartavel.py` como artefato de código ancorado por
hash. O Executor entrega `seed = master_hex`; o entrypoint deriva a
semente numérica R5 pelo algoritmo congelado do adaptador e a usa numa
simulação determinística mínima (stdlib, compatível com o worker
sintético `-I -S -B`). A unidade S01–S04 vem do artefato de dados
ancorado por hash (`data_by_seed`), não de parâmetro livre.

## Resultados por requisito

1. **Executor valida a unidade autorizada** — compromisso e etiqueta de
   unicidade SIG conferidos contra a âncora antes do consumo. Master
   errado, nonce errado e master de outra unidade bloqueiam com
   `SigBlocked` e o permit permanece não consumido. O compromisso R6 da
   unidade também confere contra a custódia descartável (4/4).
2. **Derivação congelada** — `derive-numeric-seed-v1` reproduz exatamente
   a semente numérica da custódia nas 4 unidades, no gerador, no
   verificador e no entrypoint. A semente derivada (int, intervalo R5)
   alimenta a API do gerador R5 (`initial_conditions`, grade reduzida
   descartável) sem adaptação de tipo.
3. **Uso efetivo na simulação** — o digest do resultado confere com
   cálculo independente a partir da semente numérica derivada, difere do
   uso do master bruto como semente, é determinístico para o mesmo
   master e muda com master diverso. Resultado sem master, nonce ou
   semente numérica literal.
4. **Sem acesso às demais unidades** — a extração operacional
   (`extract_authorized`) foi testada com custódia rastreada: acessa
   somente a unidade autorizada, nas 4 execuções. O worker recebe apenas
   o master da unidade; S02 é bloqueada antes da aprovação da validação.
   Limite honesto: isto prova o procedimento de extração e a interface do
   Executor; quem opera a custódia real deve extrair só a unidade
   autorizada (a verificação integral da custódia é ato do custodiante,
   anterior à ancoragem, não do executor).
5. **Resultado preservado independente do conteúdo** — fluxo completo
   S01→S04→CLOSED com outcomes completed/positive/negative/null: os 4
   resultados constam do ledger e de `result.json` durável nos snapshots,
   sem seleção por conteúdo.

## Limites honestos / o que o R7 ainda precisa ancorar

- O entrypoint testado é descartável e simula com stdlib; **não é o
  gerador científico R5**. No R7, o artefato ancorado por hash deve ser o
  entrypoint que deriva a semente numérica e chama o gerador R5
  (256³, M_L por IDs), com `code_hashes` e `environment_hash` cobrindo
  esse código e suas dependências (o perfil sintético atual do SIG é
  `synthetic-no-external-dependencies`; numpy/ambiente científico exigem
  âncora própria — decisão de desenho do R7, não do adaptador).
- Hash distinto e unicidade não são independência científica das caixas.
- A geração única e a escolha de local privado seguem sendo
  responsabilidade do procedimento de custódia de Isaías.

## Parecer

- Adaptador operacional: **verificado de ponta a ponta em descartável**.
- `ADAPTADOR-SIG-R6.md`: **confirmado para envio a Isaías** (hash
  `ebce2194…736f9`, inalterado), acompanhado deste relatório; a aprovação
  expressa do adaptador já foi registrada e a geração oficial segue sendo
  ato único de Isaías, enviando só o JSON público.
- Gate confirmatório: BLOCKED, 0 caixas; exploração liberada.
