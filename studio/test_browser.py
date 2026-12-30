from pathlib import Path
from playwright.sync_api import sync_playwright
import json
p=Path(__file__).parent
with sync_playwright() as w:
 b=w.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 page=b.new_page(viewport={'width':390,'height':844},accept_downloads=True)
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content((p/'PVGU_Studio_Previa.html').read_text());page.wait_for_selector('#pvgu46-tracker article')
 assert page.locator('#pvgu46-tracker article').count()==17
 assert page.locator('#pvgu46-M').inner_text()!='—'
 page.locator('[data-lang=en]').click();assert 'Geometric memory laboratory' in page.locator('#pvgu46-lab h2').inner_text()
 page.locator('[data-lang=es]').click();assert 'Laboratorio de memoria' in page.locator('#pvgu46-lab h2').inner_text()
 page.locator('[data-lang=pt]').click();page.locator('#pvgu46-filter').select_option('negative');assert page.locator('#pvgu46-tracker article').count()==6
 page.locator('#pvgu46-filter').select_option('all');page.locator('#pvgu46-scale').fill('0');assert page.locator('#pvgu46-M').inner_text()=='—'
 page.locator('#pvgu46-reset').click();assert page.locator('#pvgu46-M').inner_text()!='—'
 with page.expect_download() as dl:page.locator('#pvgu46-download').click()
 assert dl.value.suggested_filename=='pvgu_tensor_demo.json';assert json.loads(Path(dl.value.path()).read_text())['kind']=='synthetic_demo'
 # New historical calculators: numeric and localization controls.
 page.locator('#pvgu46-z').fill('14.44');assert 'EXTRAPOLAÇÃO' in page.locator('#pvgu46-domain').inner_text();assert '0,5110' in page.locator('#pvgu46-phi-val').inner_text()
 page.locator('[data-lang=en]').click();assert 'FORMAL EXTRAPOLATION' in page.locator('#pvgu46-domain').inner_text()
 page.locator('[data-lang=es]').click();assert 'EXTRAPOLACIÓN FORMAL' in page.locator('#pvgu46-domain').inner_text()
 page.locator('[data-lang=pt]').click();page.locator('#pvgu46-z').fill('0.1');assert '0,0086 / 0,9755' in page.locator('#pvgu46-drift').inner_text()
 page.locator('#pvgu46-vb').fill('1');page.locator('#pvgu46-tratio').fill('0');assert page.locator('#pvgu46-neff').inner_text()=='0,0000'
 # Intercept a local test fixture; no live feed or external acquisition.
 page.route('https://test.invalid/results.json',lambda r:r.fulfill(status=200,content_type='application/json',headers={'Access-Control-Allow-Origin':'*'},body=(p/'results.example.json').read_text()))
 page.locator('#pvgu46-url').fill('https://test.invalid/results.json');page.locator('#pvgu46-fetch').click();page.wait_for_function("document.getElementById('pvgu46-feedstatus').textContent.includes('Feed externo carregado')")
 page.route('https://test.invalid/bad.json',lambda r:r.fulfill(status=200,content_type='application/json',headers={'Access-Control-Allow-Origin':'*'},body='{"schema":1}'))
 page.locator('#pvgu46-url').fill('https://test.invalid/bad.json');page.locator('#pvgu46-fetch').click();page.wait_for_function("document.getElementById('pvgu46-feedstatus').textContent.includes('Falha')");assert page.locator('#pvgu46-tracker article').count()==8
 page.route('https://test.invalid/draft.json',lambda r:r.fulfill(status=200,content_type='application/json',headers={'Access-Control-Allow-Origin':'*'},body=(p/'results.draft.json').read_text()))
 page.locator('#pvgu46-url').fill('https://test.invalid/draft.json');page.locator('#pvgu46-fetch').click();page.wait_for_function("document.getElementById('pvgu46-feedstatus').textContent.includes('Falha')");assert page.locator('#pvgu46-tracker article').count()==8
 page.locator('#pvgu46-local').click();assert 'Não conectado' in page.locator('#pvgu46-feedstatus').inner_text();assert page.locator('#pvgu46-tracker article').count()==17
 assert page.evaluate('document.documentElement.scrollWidth <= innerWidth');assert not errors,errors
 page.screenshot(path=str(p/'preview_mobile.png'),full_page=True)
 page.set_viewport_size({'width':1200,'height':900});page.screenshot(path=str(p/'preview_desktop.png'),full_page=True)
 assert page.evaluate('document.documentElement.scrollWidth <= innerWidth');b.close()
 print('Browser: PT/EN/ES, 17 local records, filter, zero norm, reset, JSON download, historical calculators, valid/invalid/draft mocked feed, restore, mobile/desktop widths; no JS errors.')
