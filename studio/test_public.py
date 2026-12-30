from pathlib import Path
from playwright.sync_api import sync_playwright
import json
p=Path(__file__).parent
feed=json.loads((p/'results.json').read_text()); assert len(feed['results'])==17 and feed['publication']=='approved'
url='https://raw.githubusercontent.com/isaiasbalthazar-arch/pvgu-framework/main/studio/results.json'
with sync_playwright() as w:
 b=w.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);page=b.new_page(viewport={'width':390,'height':844});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));hits=[]
 def good(route):hits.append(route.request.url);route.fulfill(status=200,content_type='application/json',headers={'Access-Control-Allow-Origin':'*'},body=(p/'results.json').read_text())
 page.route(url,good);page.set_content((p/'PVGU_Studio_Previa.html').read_text());page.wait_for_function("document.getElementById('pvgu46-feedstatus').textContent.includes('Feed externo carregado')")
 assert hits==[url];assert page.locator('#pvgu46-tracker article').count()==17;assert page.locator('#pvgu46-modules .card').count()==8;assert page.locator('#pvgu46-frontier .card').count()==3
 assert page.locator('#pvgu46-governance').count()==1;assert 'NÃO PUBLICAR' not in page.locator('#pvgu46').inner_text();assert not page.locator('a[href*="drive.google.com"]').count()
 for lang in ['en','es','pt']:
  page.locator('[data-lang='+lang+']').click();assert page.locator('#pvgu46-tracker article').count()==17
  assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
 page.locator('#pvgu46-z').fill('14.44');assert '0,5110' in page.locator('#pvgu46-phi-val').inner_text()
 page.unroute(url);page.route(url,lambda r:r.fulfill(status=503,body='unavailable'));page.locator('#pvgu46-fetch').click();page.wait_for_function("document.getElementById('pvgu46-feedstatus').textContent.includes('Falha')");assert page.locator('#pvgu46-tracker article').count()==17
 page.locator('#pvgu46-local').click();assert page.locator('#pvgu46-tracker article').count()==17
 page.set_viewport_size({'width':1200,'height':900});assert page.evaluate('document.documentElement.scrollWidth <= innerWidth');assert not errors,errors
 page.screenshot(path=str(p/'preview_public.png'),full_page=True);b.close()
print('Public edition: 17 records, 8 module cards, 3 frontier links, governance, PT/EN/ES, calculators, automatic feed mock, HTTP failure fallback, mobile/desktop, no private Drive URLs, no JS errors.')
