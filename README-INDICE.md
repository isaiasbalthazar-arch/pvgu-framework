# PR CPC-05A + módulos fiéis Drive MASTER (prioridade)

Para revisão pessoal de Isaías. **Não mesclar sem aval explícito.**

## Conteúdo
- `docs/preregistration/`: protocolo CPC-05A congelado (13/12/2026) e adendo CPC-05A.1 congelado, cópias fiéis sem alteração.
- `drive-master/refoundation/`: conteúdo fiel dos módulos 27 (Mathematical Core 1.0), 30, 34, 35, 36, 37, 38, 39, 43 e 45, a partir do staging local baixado do Drive MASTER (prioridade 1), sem transcrição manual.
- `MANIFESTO-PACOTE.csv`: caminho, tamanho e SHA-256 de cada arquivo do pacote.
- `EXCLUIDOS-MANIFESTO.csv`: ZIPs duplicados do conteúdo e 3 arquivos com links/IDs privados do Drive, representados só por manifesto/hash.
- `VARREDURA-SEGREDOS.json`: resultado da varredura.

## Lacunas para PRs seguintes
Módulos 31, 32, 33, 40, 41, 44 e 46A (arquivos grandes/notebooks/ZIPs, ~17 MB no staging) e demais módulos do MASTER (FOUNDATION, CORE II, GENESIS, THERMO, REALITY, histórico 01–08, dados observacionais pesados) seguem em PRs por módulo, com dados brutos/mídia só por manifesto, proveniência e hash.

Gate confirmatório BLOCKED, 0 caixas. Nenhuma custódia, semente, master ou nonce incluídos.
