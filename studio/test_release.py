from pathlib import Path
from tempfile import TemporaryDirectory
from shutil import copytree
import subprocess,json
from playwright.sync_api import sync_playwright
P=Path(__file__).parent
url='https://raw.githubusercontent.com/isaiasbalthazar-arch/pvgu-framework/main/studio/results.json'
with TemporaryDirectory() as tmp:
 p=Path(tmp)/'test';copytree(P,p)
 bad=subprocess.run(['python','build.py','--approved-feed','results.draft.json','--feed-url',url],cwd=p,capture_output=True)
 assert bad.returncode!=0
 # TEST ONLY: original schema fixture, not an authorized release; temporary directory deleted.
 f=p/'mock_approval_test.json';f.write_bytes((p/'results.example.json').read_bytes())
 subprocess.run(['python','build.py','--approved-feed',f.name,'--feed-url',url],cwd=p,check=True,capture_output=True)
 with sync_playwright() as w:
  b=w.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);page=b.new_page();hits=[]
  def response(route):
   hits.append(route.request.url);route.fulfill(status=200,content_type='application/json',headers={'Access-Control-Allow-Origin':'*'},body=f.read_text())
  page.route(url,response);page.set_content((p/'PVGU_Studio_Previa.html').read_text());page.wait_for_function("document.getElementById('pvgu46-feedstatus').textContent.includes('Feed externo carregado')");assert hits==[url];assert page.locator('#pvgu46-tracker article').count()==8;assert 'NÃO PUBLICAR' not in page.locator('#pvgu46').inner_text();b.close()
print('Release simulation: draft rejected; approved-format TEST fixture loaded from mocked GitHub URL; no draft records embedded; no public write.')
