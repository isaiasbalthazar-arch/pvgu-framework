from pathlib import Path
import zipfile,csv,hashlib,io,sys
root=Path(sys.argv[1]); out=Path(sys.argv[2]); rows=[]
for p in sorted(root.glob('PVGU_Marco*.zip')):
    if not any(p.name.startswith('PVGU_Marco'+x+'_') for x in ['35','36','37','38','39','40','41','42A','42B']): continue
    with zipfile.ZipFile(p) as z:
        crc=z.testzip() is None
        m=list(csv.DictReader(io.StringIO(z.read('manifest.csv').decode())))
        ok=sum(n['file'] in z.namelist() and len(z.read(n['file']))==int(n['bytes']) and hashlib.sha256(z.read(n['file'])).hexdigest()==n['sha256'] for n in m)
        rows.append([p.name,p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest(),len(z.namelist()),len(m),ok,crc])
with (out/'auditoria_pacotes.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['zip','bytes','sha256','membros','manifestados','sha256_e_tamanho_ok','crc_ok']);w.writerows(rows)
print('ZIPs:',len(rows),'Manifestos:',sum(r[4] for r in rows),'OK:',sum(r[5] for r in rows)); assert len(rows)==9 and all(r[4]==r[5] and r[6] for r in rows)
