# Interligação Drive MASTER → programa → GitHub (14/12/2026)
- Inventário recursivo somente leitura: 839 itens (83 pastas, 756 arquivos), 2.395.854.154 bytes declarados. Drive não alterado.
- Prioridade 1 (Mathematical Core 27, marcos 30–45, Studio 46A): 199 arquivos; 197 baixados para staging (19.549.973 bytes) com SHA-256; 2 derived.csv >5 MB só manifesto (8.376.093 e 7.449.592 bytes).
- Hashes únicos: 191; 2 grupos duplicados, 6 cópias excedentes (ZIPs vs conteúdo).
- Varredura de segredos: 180 arquivos texto/notebook escaneados, 0 achados (api_key/secret/password/token, chave privada, AWS, GitHub token, bearer).
- Programa: integrations/drive_manifest.py + comando `operations.py drive-manifest`; testes 2/2; verificação local 197/197 hashes OK. Proveniência apenas, nenhuma aprovação científica.
- GitHub: pacote PR local pronto (manifesto público sem IDs/links); branch/PR não abertos por falta de rota segura sem browser nesta execução; merge nunca sem aval de Isaías.
