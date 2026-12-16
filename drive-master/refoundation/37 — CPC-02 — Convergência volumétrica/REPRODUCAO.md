# Reprodução do Marco 37
Pacote contém originais compactados dos marcos 35 e 36, dependências intactas extraídas do Marco 36, protocolo e novos resultados. Em diretório novo, extraia este pacote e renomeie/remova apenas a cópia de results.csv (arquivo dos novos cálculos), para evitar duplicação de linhas. Extraia `inputs/PVGU_Marco35_CPC01_CPC02.zip` em subdiretório `PVGU_CPC01_02` (contendo diretamente o manifest.csv e os demais membros). Dependências: Python, NumPy, SciPy, pandas, numba e matplotlib. Executar:
```
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -u run37.py 20261231 only600
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -u run37.py 20261232 both
python summarize37.py
```
`run37.py` utiliza as funções originais de marco36.py, importadas da pasta dependencies, e conserva o manifesto histórico; o código verifica o manifesto 35 antes de iniciar. `summarize37.py` combina exclusivamente as linhas L400/L600 do Marco 36 com as novas linhas. Novas simulações sintéticas convencionais PM, não dados astronômicos observados. A normalização, sementes, corte, passos, amostra e demais parâmetros são os do protocolo. Nenhuma modificação da ação gravitacional.
