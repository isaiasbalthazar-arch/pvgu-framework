"""Compose local Blogger previews from an existing private 0.2.0 plan. No network or publication."""
from pathlib import Path
import json

BEGIN = '<!-- PVGU-MANAGER-BEGIN -->'
END = '<!-- PVGU-MANAGER-END -->'
RULES = Path(__file__).with_name('editorial_rules.json')


def apply_rules(prefix, rules):
    for old, new in rules:
        if prefix.count(old) != 1:
            raise ValueError('Unexpected editorial source: ' + old[:100])
        prefix = prefix.replace(old, new, 1)
    return prefix


def compose_previews(plan_path, output_dir, snippet):
    rules = json.loads(RULES.read_text(encoding='utf-8'))
    plan = json.loads(Path(plan_path).read_text(encoding='utf-8'))
    if plan.get('schema') != 1 or plan.get('commit') != rules['base_commit']:
        raise ValueError('Expected the private 0.2.0 publication plan')
    pages = plan['pages']
    names = {'PVGU Portal + Studio': 'Portal', 'PVGU Studio — Scientific Research Laboratory': 'Studio'}
    if len(pages) != 2 or {x['before']['title'] for x in pages} != set(names):
        raise ValueError('Unexpected page set')
    if snippet.count('id="pvgu46"') != 1 or BEGIN in snippet or END in snippet:
        raise ValueError('Unexpected Studio fragment')
    files = {}
    for page in pages:
        name = names[page['before']['title']]
        old = page['after']
        if old.count(BEGIN) != 1 or old.count(END) != 1 or old.count('id="pvgu46"') != 1:
            raise ValueError('Unexpected managed block')
        prefix, rest = old.split(BEGIN, 1)
        _, suffix = rest.split(END, 1)
        if suffix.strip():
            raise ValueError('Unexpected trailing content')
        prefix = apply_rules(prefix, rules['pages'][name])
        content = prefix + BEGIN + '\n' + snippet.strip() + '\n' + END + suffix
        if content.count('id="pvgu46"') != 1:
            raise ValueError('Duplicate laboratory')
        files[name + '_0.2.1_PREVIA.html'] = '<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"></head><body><p style="padding:12px;border:1px solid #b45309">PRÉVIA LOCAL 0.2.1 — NÃO PUBLICAR</p>' + content + '</body></html>'
    dest = Path(output_dir)
    dest.mkdir(parents=True, exist_ok=True)
    if any((dest / name).exists() for name in files):
        raise FileExistsError('Preview files already exist; choose a new output directory')
    for name, data in files.items():
        (dest / name).write_text(data, encoding='utf-8')
    return list(files)
