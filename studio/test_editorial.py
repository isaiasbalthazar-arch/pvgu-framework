import json
from pathlib import Path
from tempfile import TemporaryDirectory
from blogger_editorial import apply_rules, compose_previews, RULES, BEGIN, END

rules = json.loads(RULES.read_text(encoding='utf-8'))
names = {'Portal': 'PVGU Portal + Studio', 'Studio': 'PVGU Studio — Scientific Research Laboratory'}
snippet = '<div id="pvgu46">0.2.1</div>'
with TemporaryDirectory() as tmp:
    p = Path(tmp)
    pages = []
    for key, title in names.items():
        prefix = '\n'.join(old for old, new in rules['pages'][key])
        corrected = apply_rules(prefix, rules['pages'][key])
        for old, new in rules['pages'][key]:
            assert new in corrected
        pages.append({'before': {'title': title}, 'after': prefix + BEGIN + '<div id="pvgu46">0.2.0</div>' + END})
    plan = {'schema': 1, 'commit': rules['base_commit'], 'pages': pages}
    src = p / 'plan.json'
    src.write_text(json.dumps(plan), encoding='utf-8')
    files = compose_previews(src, p / 'out', snippet)
    assert len(files) == 2
    for name in files:
        html = (p / 'out' / name).read_text(encoding='utf-8')
        assert html.count('id="pvgu46"') == 1 and snippet in html and 'NÃO PUBLICAR' in html
    try:
        compose_previews(src, p / 'out', snippet)
        raise AssertionError('Overwrite not rejected')
    except FileExistsError:
        pass
    for key in ('Portal', 'Studio'):
        try:
            apply_rules('unexpected content', rules['pages'][key])
            raise AssertionError('Unexpected prefix not rejected')
        except ValueError:
            pass
    plan['commit'] = 'wrong'
    src.write_text(json.dumps(plan), encoding='utf-8')
    try:
        compose_previews(src, p / 'bad', snippet)
        raise AssertionError('Wrong base not rejected')
    except ValueError:
        assert not (p / 'bad').exists()
print('Editorial: 9 exact replacements, two previews, draft warning, no overwrite, unexpected prefixes and wrong base rejected.')
