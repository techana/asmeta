"""Build the public static catalogue from its editable UTF-8 source."""
import csv
from html import escape
import json
from pathlib import Path
import re
import tempfile
from collections import defaultdict


def validate(rows):
    seen = {}
    for row in rows:
        for field, prefix in [('id','AS'), ('release','AR'), ('dump','AD')]:
            if not re.fullmatch(prefix + r'[0-9]{6}', row[field]):
                raise ValueError(row[field])
        if not re.fullmatch('[0-9a-f]{40}', row['sha1']):
            raise ValueError(row['sha1'])
        if not (row['title_ar'] or row['title_en']) or not row['platform']:
            raise ValueError(row['id'])
        if row['year'] and not re.fullmatch('[0-9]{4}', row['year']):
            raise ValueError(row['year'])
        for key in ('dump', 'sha1'):
            if row[key] in seen:
                raise ValueError('Duplicate ' + row[key])
            seen[row[key]] = True
        for key, fields in [('id', ['title_ar','title_en']),
                            ('release', ['id','platform','languages','publisher','year'])]:
            values = tuple(row[f] for f in fields)
            if seen.setdefault(row[key], values) != values:
                raise ValueError('Inconsistent ' + row[key])


def write_json(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')


def build(folder):
    with Path('data/catalogue.csv').open(encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f))
    validate(rows)
    api = folder/'api/v1'
    for sub in ['software','sha1']:
        (api/sub).mkdir(parents=True, exist_ok=True)
    groups = defaultdict(list)
    for row in rows:
        groups[row['id']].append(row)
        write_json(api/'sha1'/(row['sha1']+'.json'), row)
    for key, records in groups.items():
        write_json(api/'software'/(key+'.json'), records)
    write_json(api/'database.json', rows)
    (folder/'catalogue.csv').write_bytes(Path('data/catalogue.csv').read_bytes())
    page = ['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>AraSoft Metadata | فهرس البرمجيات العربية</title>
<style>body{max-width:62rem;margin:3em auto;padding:0 5%;font:1.05rem/1.6 system-ui;background:#faf9f5;color:#133239}
a{color:#00645e} input{font:inherit;width:100%;padding:.6em;box-sizing:border-box}
article{padding:1em 0;border-bottom:1px solid #bbc9c6} b{font-size:1.25em} small{overflow-wrap:anywhere}</style>
<h1>AraSoft Metadata</h1><h2 lang="ar" dir="rtl">فهرس البرمجيات العربية</h2>
<p><a href="api/v1/database.json">JSON</a> · <a href="catalogue.csv">CSV</a></p>
<label>Search by title, code or SHA-1 · ابحث بالعنوان أو الرمز أو البصمة
<input type="search" dir="auto" oninput="for(const a of document.querySelectorAll('article'))a.hidden=!a.textContent.toLowerCase().includes(this.value.toLowerCase().trim())"></label>''']
    for r in rows:
        x = {k:escape(v) for k,v in r.items()}
        facts = ' · '.join(dict.fromkeys(x[k] for k in ('platform','year','embedded_code','archive_code','publisher') if x[k]))
        page.append(f"""<article><b dir="rtl" lang="ar">{x['title_ar']}</b> · {x['title_en']}<br>
{facts}<br><small><a href="api/v1/software/{x['id']}.json">{x['id']}</a> ·
<a href="api/v1/sha1/{x['sha1']}.json">{x['sha1']}</a></small></article>""")
    (folder/'index.html').write_text('\n'.join(page)+'</html>', encoding='utf-8')
    return len(rows)


if __name__ == '__main__':
    target = Path('public')
    if target.exists():
        raise SystemExit('Choose a clean build directory by moving public/ aside first.')
    with tempfile.TemporaryDirectory(dir='.') as tmp:
        stage = Path(tmp)/'public'
        count = build(stage)
        stage.rename(target)
    print(f'Built {count} records.')
