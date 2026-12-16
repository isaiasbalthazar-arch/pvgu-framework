# PR módulos grandes Drive MASTER (31–33, 40, 41, 44, 46A)

Para revisão pessoal de Isaías. **Não mesclar sem aval explícito. Pacote preparado localmente em 16/12/2026; PR ainda não aberto.**

## Conteúdo
- `drive-master/refoundation/`: conteúdo fiel dos módulos 31, 32, 33, 40, 41, 44 e 46A a partir do staging local do Drive MASTER (prioridade 1), sem transcrição manual: 65 arquivos de módulo incluídos.
- Arquivos zerados no staging (audit.json dos módulos 31, 33 e 41; summary.json do 32) foram restaurados do ZIP do próprio módulo, com hash conferindo com o `manifest.csv` do módulo. Fontes do 46A ausentes no staging e limpas na varredura (core.js, ui.js, test_browser.py, test_core.js) foram extraídas do ZIP do módulo, também com hash conferido.
- `EXCLUIDOS-MANIFESTO.csv`: 24 itens fora do pacote com tamanho e SHA-256 — ZIPs contêineres, arquivos com links/IDs do Drive, `derived.csv` pesados dos módulos 31 (7.449.592 B) e 32 (8.376.093 B) e prévias PNG do 46A. Nada foi apagado da origem.
- `MANIFESTO-PACOTE.csv`, `SHA256SUMS.txt` e `VARREDURA-SEGREDOS.json`: manifesto, hashes verificáveis e varredura.

## Ressalvas honestas
- Módulo 44: catálogo/inventário/matriz/relatório/source_map contêm links/IDs do Drive e ficaram só no manifesto; o índice de células (1.360.882 B) entrou. Sem esses arquivos, o 44 no GitHub é parcial por desenho, não por perda.
- Módulo 46A: HTML/TXT/README/build.py/results.example.json contêm links/IDs do Drive e ficaram só no manifesto; entraram core.js, ui.js, testes, manifest.csv e tests.log.
- `derived.csv` dos módulos 31/32 não entrou por peso; hash e tamanho estão no manifesto de excluídos para conferência contra o Drive/ZIP.
- Restante do MASTER (FOUNDATION, CORE II, GENESIS, THERMO, REALITY, histórico 01–08, dados observacionais pesados) segue em pacotes seguintes, dados brutos/mídia só por manifesto, proveniência e hash.

Gate confirmatório BLOCKED, 0 caixas. Nenhuma custódia, semente, master ou nonce incluídos.
