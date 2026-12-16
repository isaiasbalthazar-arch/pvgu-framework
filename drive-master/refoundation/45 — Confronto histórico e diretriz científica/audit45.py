from pathlib import Path
import csv,hashlib,zipfile,io
root=Path('/mnt/data'); out=Path(__file__).parent
rows=[]
for name in ('PVGU_Marco43_Revisao.zip','PVGU_Marco44_Auditoria_Historica.zip'):
 p=root/name
 with zipfile.ZipFile(p) as z:
  assert z.testzip() is None
  for r in csv.DictReader(io.StringIO(z.read('manifest.csv').decode())):
   b=z.read(r['file']); h=hashlib.sha256(b).hexdigest(); assert h==r['sha256'] and len(b)==int(r['bytes'])
   rows.append([name,r['file'],len(b),h,'OK'])
with (out/'input_audit.csv').open('w') as f:
 w=csv.writer(f); w.writerow(['zip','file','bytes','sha256','status']);w.writerows(rows)
print(f'{len(rows)} manifest entries verified; no discrepancies; no scientific notebooks executed.')
