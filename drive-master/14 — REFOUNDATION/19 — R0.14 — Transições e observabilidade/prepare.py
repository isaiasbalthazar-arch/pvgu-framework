# Prepare BORG input files (original archives must be in /mnt/data).
import hashlib, pathlib, tarfile, shutil, zipfile
base=pathlib.Path('/mnt/data'); out=base/'transition_audit';out.mkdir(exist_ok=True)
for name,expected in [('density','b9ccf0a1703c9a33b970538111576279da4cbc8c1104272dae53015c500acdc4'),('tweb','0a182385d580107a66224ab56748ee1a564b205f6001c81b6bec181e87f99239')]:
 p=base/f'borg_sdss_{name}.tar.gz';dest=out/f'borg_sdss_{name}.npz'
 with p.open('rb') as f: assert hashlib.file_digest(f,'sha256').hexdigest()==expected
 with tarfile.open(p) as t:
  m=t.getmember(dest.name)
  with t.extractfile(m) as src,dest.open('wb') as dst: shutil.copyfileobj(src,dst,1024*1024)
 with zipfile.ZipFile(dest) as z: assert z.testzip() is None
