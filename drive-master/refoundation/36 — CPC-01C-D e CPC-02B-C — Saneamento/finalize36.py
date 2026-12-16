from pathlib import Path
import pandas as pd, numpy as np, subprocess,sys,hashlib,csv,zipfile
O=Path(__file__).parent
subprocess.run([sys.executable,str(O/'summarize36.py')],check=True)
d=pd.read_csv(O/'results.csv');t=pd.read_csv(O/'triagem.csv');lin=pd.read_csv(O/'linear_volume.csv');pair=pd.read_csv(O/'pair_linear.csv')
checks=d[['mass_error','identity_error','parseval_rel']].max()
rows=[]
for _,r in t.iterrows():
 rows.append(f"{r.control} | {r.R:g} | {r.delta_M_pct:.6f}% | {r.delta_sigma_pct:.6f}% | {r.max_delta_quartile:.6f} | {'PASS' if r.pass_M and r.pass_sigma and r.pass_quartile else 'FAIL'}")
report='''# PVGU — REFOUNDATION | Marco 36 — CPC-01C/D e CPC-02B/C
Referência: 09/12/2026 (Brasil). Investigador: Isaías Balthazar da Silva.
## Proveniência e escopo
Marco 35: todas as 15 entradas de manifesto SHA-256 conferidas. Protocolo escrito antes dos cálculos; extensão L600 registrada separadamente antes de sua execução. Não se alteraram originais, tolerâncias ou cosmologia. PM convencional, transferência aproximada sem bárions explícitos, sem BAO, condições Zel'dovich a=0.02, não observação, não teste de extensão gravitacional. Normalização de ensemble do Marco 35; não renormalizar realizações. O código marco36.py importa cpc0102.py, genese01.py, genese02.py e particle_test.py, cópias inalteradas do Marco 35. Reproduzir em pasta irmã de PVGU_CPC01_02 (manifesto e membros originais necessários), em pasta de saída sem results.csv preexistente: python marco36.py; python linear36.py; python pair36.py; python volume600.py 20261230 (extensão); python summarize36.py. Arquivos de saída contêm 2 escalas por evolução, extremos z49 e z0, não a trajetória completa. Cada diagnóstico usa amostragem uniforme de até 262144 IDs fixos (seed 361) dentro da realização, não mesmos IDs entre cargas diferentes. Quartis redefinidos por densidade inicial; comparações de médias de quartis podem ocultar variabilidade. sigma medido na malha inteira. Não calcular significância a partir dos controles correlacionados.
## Resultados de triagem
Controle | R (Mpc/h) | delta M_L relativo | delta sigma relativo | max delta quartil | resultado conjunto
'''+'\n'.join(rows)+f'''
## CPC-01C/D
L200: 96 e 128 cubos, modos comuns preservados, banda esférica adicional entre pi*96/200 e pi*128/200. Diagnóstico 64³. Três configurações espaciais e uma temporal. Todos os critérios espaciais e temporais deste teste satisfeitos. Novos modos de alta frequência pouco alteram M_L nas escalas suavizadas adotadas; não implica irrelevância de estrutura submalha. Uma nova semente; não é convergência assintótica nem generalização para escalas menores. CPC-01A/B do Marco35 e C/D do Marco36: triagem operacional satisfeita no domínio R8/16, L200, PM, resoluções avaliadas. CPC-01 global pode ser encerrado operacionalmente para esse domínio, não como certificado geral; reabrir se mudar escala, modelo, observável ou tolerância.
## CPC-02B/C
Duas sementes acopladas por modos físicos comuns entre L200 e L400, não subvolumes encaixados. Coeficientes gaussianos padronizados iguais, amplitude física proporcional a L^(-3/2), outros modos independentes. Não eliminar variância cósmica. Média das duas sementes: memória e quartis passam em R8/R16, sigma R8 passa, sigma R16 falha (ambas as sementes separadamente também falham neste critério). O uso de 262144 IDs limita comparabilidade exata com Marco35, que usou todos os IDs. Não inferir tendência de convergência a partir de comparação de sementes diferentes.
'''
if 'volume600' in set(d.case):
 r=t[t.control=='volume400_600_pares'];report+='Extensão L600 (uma semente, 192³ = 7077888 partículas): '+('; '.join(f"R{x.R:g}: M_L {x.M_L_a:.6f}→{x.M_L_b:.6f}, sigma {x.sigma_a:.6f}→{x.sigma_b:.6f}, {'todos passam' if x.pass_M and x.pass_sigma and x.pass_quartile else 'falha em ao menos um critério'}" for _,x in r.iterrows()))+'. Não substituir as médias L200/400 por este par. CPC-02 permanece aberto: uma realização L600 não estima dispersão entre sementes.\n'
else:report+='L600 não produziu resultado PM completo neste marco; consultar log e código de saída. Diagnóstico linear disponível, não substitui simulação. CPC-02 permanece aberto.\n'
report+=f'''## Controle analítico de volume
linear36.py calcula soma discreta da variância linear, integral contínua dos modos ausentes e variância de sigma² de campo gaussiano com pesos conjugados. Desvio relativo de sigma via método delta (aproximação), não incerteza da simulação PM. L400: fração longa R8=.4216%, R16=1.6864%; L600=.1057%/.4296%; L800=.0379%/.1548%. pair36.py calcula covariância linear nos modos compartilhados; correlação esperada das variâncias L200/400 ~.348/.335, desvio do log da razão de sigma ~3.34%/7.52% (independente ~3.78%/8.49%). Isso reduz, mas não elimina variabilidade. Não atribuir divergência não linear somente aos modos longos. Diagnóstico analítico posterior ao protocolo inicial.
## Controles e balanço
Resultados: {len(d)} linhas, {len(d)//2} novas evoluções concluídas. Máximos massa {checks.mass_error:.6e}, identidade MC16 {checks.identity_error:.6e}, Parseval relativo {checks.parseval_rel:.6e}; inicial M_L={d.initial_corr.min():.16g}–{d.initial_corr.max():.16g} por construção. Controles de triagem são diagnósticos correlacionados. Código de saída principal: {(O/'exitcode').read_text().strip() if (O/'exitcode').exists() else 'não registrado'}; extensão: {(O/'exit600').read_text().strip() if (O/'exit600').exists() else 'não registrado'}.
Positivo: CPC-01C e D satisfeitos no domínio, memória volumétrica L200/400 estável. Negativo: sigma R16 não passou L200/400; não se pode substituir a convergência da amplitude pela estabilidade de correlação. Inconclusivo: convergência volumétrica de ensemble, amplitude não linear em caixas maiores, generalização para outros modelos e observáveis. CPC-02C parcial (pareamento implementado, só duas sementes); CPC-03 a CPC-10 inalterados. Nenhuma nova evidência de física adicional; CPC-05 não iniciado. Próxima etapa: replicar L600 com sementes adicionais e congelar critério volumétrico; usar conjunto de volumes maiores se necessário. Não flexibilizar tolerâncias post-hoc.
'''
(O/'relatorio.md').write_text(report)
(O/'status_cpc.csv').write_text('codigo,status,escopo\nCPC-01A,triagem aprovada,Marco35\nCPC-01B,triagem aprovada,Marco35\nCPC-01C,triagem aprovada,Marco36 R8 e R16 L200\nCPC-01D,triagem aprovada,Marco36 128 cubo 48 e 96 passos\nCPC-01,fechamento operacional delimitado,PM R8 e R16 L200\nCPC-02B,parcial,L200 e L400 duas sementes L600 piloto se completo\nCPC-02C,parcial,modos comuns acoplados variancia cosmica nao certificada\nCPC-02,inconclusiva,convergencia volumetrica ensemble nao demonstrada\nCPC-03 a CPC-10,inalteradas,Marco34 e 35\n')
diary=O.parent/'diario_Marco36_CPC01_CPC02.md';diary.write_text('# Diário científico — Marco 36 — 09/12/2026\nCPC-01C/D aprovados na triagem R8/R16, L200 e 96/128³; fechamento operacional delimitado de CPC-01. CPC-02: duas sementes L200/400 com modos comuns acoplados; memória passa, sigma R16 falha; extensão L600 '+('concluída em uma semente.' if 'volume600' in set(d.case) else 'não concluída.')+' Não certificar convergência volumétrica. CPC-02 aberto. Não executar CPC-05. Ver relatório e triagem. Dados sintéticos ΛCDM, nenhuma nova evidência de física adicional. Originais preservados.\n')
files=sorted(p for p in O.iterdir() if p.is_file() and p.name!='manifest.csv')
with (O/'manifest.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['file','bytes','sha256']);w.writerows((p.name,p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest()) for p in files)
archive=O.parent/'PVGU_Marco36_CPC01_CPC02.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
 for p in files+[O/'manifest.csv']:z.write(p,p.name)
with zipfile.ZipFile(archive) as z:assert z.testzip() is None
print('ARCHIVE',archive,archive.stat().st_size,'members',len(files)+1)
