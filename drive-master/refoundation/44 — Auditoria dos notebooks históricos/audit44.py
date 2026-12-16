from pathlib import Path
import hashlib, json, csv, collections, re, ast, sys
P=Path(__file__).parent; D=P/'inputs'; O=P/'analise'; O.mkdir(exist_ok=True)
def sha(x):return hashlib.sha256(x).hexdigest()
def clean(s):
 s=re.sub(r'\x1b\[[0-9;]*[A-Za-z]','',s)
 # remove common credentials from exports; do not execute content
 s=re.sub(r'(?i)(api[_ -]?key|token|password|secret|authorization)(\s*[:=]\s*)([^\s,;]+)',r'\1\2[REDACTED]',s)
 s=re.sub(r'https?://[^\s\'"<>]+(?:key|token|password)=[^\s\'"<>]+','[URL REDACTED]',s,flags=re.I)
 return s

def joined(x):return ''.join(x) if isinstance(x,list) else str(x or '')
def getout(c):
 out=[]
 for a in c.get('outputs',[]):
  if a.get('output_type')=='error':out.append('ERROR: '+str(a.get('ename'))+': '+str(a.get('evalue')))
  elif 'text' in a:out.append(joined(a['text']))
  elif 'text/plain' in a.get('data',{}):out.append(joined(a['data']['text/plain']))
 return clean('\n'.join(out))
rows=[]; groups={}; cellrows=[]
for f in sorted(D.rglob('*')):
 if not f.is_file():continue
 raw=f.read_bytes(); obj=json.loads(raw); cells=obj['cells']; sources=[joined(c.get('source')) for c in cells if c['cell_type']=='code']; norm=[s.strip() for s in sources if s.strip()]; h=sha('\n\x00\n'.join(norm).encode()); errors=[(i+1,a.get('ename','')) for i,c in enumerate(cells) for a in c.get('outputs',[]) if a.get('output_type')=='error']; row={'file':str(f.relative_to(D)),'bytes':len(raw),'sha256':sha(raw),'code_sha256':h,'cells':len(cells),'nonempty_code_cells':len(norm),'markdown_cells':sum(c['cell_type']=='markdown' for c in cells),'cells_with_outputs':sum(bool(c.get('outputs')) for c in cells),'error_outputs':len(errors),'error_types':';'.join(f'{i}:{e}' for i,e in errors),'executed_cells_marked':sum(c.get('execution_count') is not None for c in cells)};rows.append(row); groups.setdefault(h,[]).append((row,cells))
# Stable ID by representative path, largest copy (not assumed newest). Inspect all nonempty code groups.
ordered=sorted(groups.items(),key=lambda x:max(x[1],key=lambda p:p[0]['bytes'])[0]['file'].lower()); digest=[]; gro=[]
interesting=re.compile(r'(?i)\b(verdict|veredicto|conclus|result|p.value|p_value|pvalue|chi2|χ²|bic|aic|bayes|logz|rmse|pearson|spearman|sigma|p_emp|p_null|correl|ganho|fail|pass|rejei|reject|null|nulo|coer[eê]ncia|overlap|mean|median|observ|synthetic|sint[eé]tic|real data|mock|signific|freq|alpha|α|onda|lensing|shapiro|estabilidade|stability|ratio|p\s*[=<])')
for num,(h,items) in enumerate(ordered,1):
 row,cells=max(items,key=lambda p:p[0]['bytes']); gid=f'G{num:02d}';
 for r,_ in items:r['group']=gid
 gro.append({'group':gid,'representative':row['file'],'copies':len(items),'distinct_raw_sha256':len({r['sha256'] for r,_ in items}),'code_cells':row['nonempty_code_cells'],'cells':len(cells),'error_outputs_representative':row['error_outputs'],'members':' | '.join(r['file'] for r,_ in items)})
 summary=[]; full=[]; ncode=0
 for i,c in enumerate(cells,1):
  s=clean(joined(c.get('source'))); o=getout(c); typ=c['cell_type']; full.append(f'\n### Célula {i} — {typ}\n{s}\n'+(f'\nSAÍDA TEXTUAL ARQUIVADA:\n{o}\n' if o else ''))
  if typ=='code' and s.strip():ncode+=1
  lines=s.splitlines(); comments=[l.strip() for l in lines if l.strip().startswith('#') and len(l.strip('# '))>5]; code=[l.strip() for l in lines if l.strip() and (re.match(r'\s*(def |class |from |import )',l) or re.search(r'(?i)(read_csv|loadtxt|np\.load|requests\.get|wget|random\.|default_rng|np\.random|dynesty|curve_fit|least_squares|chi2\s*=|logz|bic\s*=|p_value\s*=|pearsonr\(|spearmanr\()',l))]; ol=[l.strip() for l in o.splitlines() if l.strip()]; good=[l for l in ol if interesting.search(l) and len(l)<350 and not re.search(r'(?i)(downloading|requirement already|collecting|progress|https?://|pip install|/usr/local/lib)',l)]; 
  if typ=='markdown': brief=' '.join(s.split())[:220]
  else:brief=' / '.join(comments[:2] or [l.strip() for l in lines if l.strip()][:1])[:200]
  output=' | '.join((good[-4:] if good else ol[-2:]))[:450]
  if brief or output:summary.append(f'{i:03d} {typ[0]} {brief}'+(' | CODE: '+' / '.join(code[:3])[:200] if code else '')+(' | OUT: '+output if output else ''))
  cellrows.append({'group':gid,'representative':row['file'],'cell':i,'type':typ,'source_chars':len(s),'text_output_chars':len(o),'error_outputs':sum(a.get('output_type')=='error' for a in c.get('outputs',[])),'execution_count':c.get('execution_count'),'summary':brief,'code_evidence':' / '.join(code[:6])[:700],'output_evidence':output})
 (O/f'{gid}_celulas.txt').write_text('\n'.join(full))
 (O/f'{gid}_digest.txt').write_text('\n'.join(summary))
 digest.append(f'\n=== {gid} | {row["file"]} | {len(items)} copies | {ncode} code ===\n'+'\n'.join(summary))
for name,data in [('inventario.csv',rows),('grupos.csv',gro),('celulas.csv',cellrows)]:
 with (P/name).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
(P/'digest.txt').write_text('\n'.join(digest))
print('notebooks',len(rows),'bytes',sum(r['bytes'] for r in rows),'raw_distinct',len({r['sha256'] for r in rows}),'groups',len(gro),'total_cells',sum(r['cells'] for r in rows),'rep_cells',sum(r['cells'] for r in gro),'rep_code',sum(r['code_cells'] for r in gro),'all_errors',sum(r['error_outputs'] for r in rows),'rep_errors',sum(r['error_outputs_representative'] for r in gro),'nonempty',sum(r['code_cells']>0 for r in gro))
for r in gro: print(r['group'],r['representative'],r['copies'],r['code_cells'],r['error_outputs_representative'])
