# Adaptador formal R6 ↔ SIG v0.10.1 RC — proposta para aprovação de Isaías

## Problema certificado
- R6/R5: semente numérica em [1, 4294967295] (~32 bits), nonce de 256 bits,
  compromisso `SHA256("PVGU|46B|CPC-05A.1-R5|seed-commitment-v2|id|seed|nonce")`.
- SIG v0.10.1 RC congelado (`sig_v10_1.py`, SHA-256
  `8a4f03c8fafd01fba80fb30339c3cbab5ee5adb60beff46a74a642252ad5288b`, idêntico na
  cópia operacional do SRE): `seed_commitment = digest(["PVGU-SIG-v10-seed", seed, nonce])`,
  `seed_uniqueness_tag = digest(["PVGU-SIG-v10-seed-uniqueness", seed])`, JSON canônico;
  o Executor exige `seed` string com ≥32 caracteres e a documentação exige ≥128 bits
  para a etiqueta pública de unicidade.
- Logo, a semente numérica R6 **não pode** ser a `seed` do SIG: a etiqueta pública
  seria buscável por dicionário em ~2^32.

## Adaptador proposto (não altera R5 nem o SIG)
Por unidade S01–S04, a custódia guarda um **segredo-mestre de 256 bits**
(`master_hex`, só na custódia) e dois nonces independentes de 256 bits.
1. Semente numérica R5 derivada deterministicamente:
   `seed = int(SHA256("PVGU|46B|CPC-05A.1-R5|derive-numeric-seed-v1|id|master_hex")[0:4], big) mod 4294967295 + 1`
2. Compromisso R6 inalterado: domínio, schema, papéis e intervalo do R5.
3. SIG recebe `seed = master_hex` (64 caracteres hex, 256 bits) e
   `nonce = sig_nonce_hex`; compromisso e etiqueta de unicidade pelas fórmulas
   congeladas do SIG, publicados no bloco `sig_adapter` do arquivo público.
4. Unicidade exigida e verificada para seed numérica, master, nonces,
   compromissos e etiquetas (4 valores distintos em cada campo).

## O que isto preserva e o que exige decisão
- Preserva: intervalo/papéis/domínio R5, fórmulas SIG congeladas, cegamento
  (master e nonces nunca saem da custódia até a revelação prevista).
- Exige aprovação expressa de Isaías: a derivação determinística da semente
  numérica a partir do segredo-mestre é elemento novo do procedimento R6.
  Sem essa aprovação, o gerador v2 recusa `--confirmar`.
- Limite honesto: a etiqueta SIG prova unicidade do segredo-mestre entre as
  unidades ancoradas; a unicidade da semente numérica derivada é verificada
  pelo verificador contra a custódia antes da ancoragem. Hash distinto não é
  independência científica.
