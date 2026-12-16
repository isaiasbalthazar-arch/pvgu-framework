# PVGU — R6 v2 | Correções R6-01..07 e adaptador SIG

Isaías, meu amigo: auditoria recebida, achados reproduzidos em espírito e
corrigidos pontualmente, sem reconstruir a arquitetura, sem tocar nos
originais e sem gerar nenhuma semente real.

## Correções
| ID | Correção v2 |
|---|---|
| R6-01/02 | Verificador exige exatamente S01,S02,S03,S04, nesta ordem, na custódia, nos compromissos R6 e no bloco SIG; vazio/parcial/extras falham |
| R6-03 | Papéis validados exatamente (R6 PT e SIG EN), no mapa e em cada compromisso |
| R6-04 | Domínio, schema, algoritmo, canonicalização, encoding, seed_range, nonce_bits e condições validados contra constantes; schema fechado, sem campos extras/ausentes, chaves duplicadas rejeitadas |
| R6-05 | Criação exclusiva `O_CREAT\|O_EXCL\|O_NOFOLLOW` nos dois arquivos; existência prévia bloqueia antes de gerar; bytes existentes intactos nos testes |
| R6-06 | Unicidade de seed numérica, segredo-mestre, nonces, compromissos e etiquetas: 4 distintos em cada campo, no gerador e no verificador |
| R6-07 | Mesmo caminho, symlink e hardlink entre custódia e público bloqueados antes de qualquer escrita |
| Permissões | Custódia nasce `0600` via `os.open(...,0o600)` + `fchmod`, nunca existe com permissão ampla; fsync de arquivo e diretório |
| Recuperação | Se o público falhar após a custódia, não se gera de novo: `verificar... --emitir-publico` deriva o público da custódia, também sem sobrescrita |

## Compatibilidade SIG v0.10.1 RC
Certificado no código congelado (`sig_v10_1.py` SHA-256
`8a4f03c8…5288b`, idêntico na cópia operacional): fórmulas JSON canônico,
Executor exige seed string ≥32 caracteres, etiqueta exige ≥128 bits.
A semente numérica R6 (~32 bits) não pode alimentar a etiqueta pública.
Adaptador formal proposto em `ADAPTADOR-SIG-R6.md`: segredo-mestre de
256 bits só na custódia, semente numérica R5 derivada deterministicamente,
SIG recebe o mestre como seed. **Não altera R5 nem SIG, mas é elemento novo
do procedimento e exige sua aprovação expressa** — o gerador recusa
`--confirmar` sem `--adaptador-sig-aprovado`.

## Testes
`tests/test_r6_v2.py`: **10/10 aprovados**, só descartáveis em diretório
temporário — válido+0600, simulação sem escrita, bloqueio sem aprovação do
adaptador, R6-01..07, mutações (extra/ausente/hash/chaves duplicadas/S05),
fórmulas SIG congeladas e recuperação exclusiva do público.

## Preservação
Originais intactos: `gerar_compromissos_r6.py` `a1ce7b14…bfc3`,
`verificar_compromissos_r6.py` `0c2e940c…152e`. v2 em pasta própria.

## Parecer
- Scripts R6 v2: correções aplicadas e testadas.
- Geração definitiva: **bloqueada até você aprovar o adaptador SIG**.
- Aprovado o adaptador, você roda uma única vez e envia só o JSON público.
- Gate confirmatório segue BLOCKED, 0 caixas; exploração liberada.
