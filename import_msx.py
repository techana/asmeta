"""Import reviewed MSX facts from a pair of catalogue exports."""
import csv
from pathlib import Path
import sys

FIELDS = 'id release dump title_ar title_en platform languages year publisher embedded_code archive_code sha1 evidence source'.split()


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as fp:
        return list(csv.DictReader(fp))


def collect(folder):
    names = {r['sha1']: r['proposed'] for r in read(folder/'filename-preview.csv')}
    for row in read(folder/'romm-local.csv'):
        sha = row['sha1']
        if sha not in names or row['match'] == 'unmatched':
            continue
        lang = {'عربي':'ar', 'إنجليزي':'en', 'فرنسي':'fr'}
        languages = '|'.join(lang[x] for x in row['language'].split(' / '))
        platform = {'ام اس اكس':'MSX1', 'ام اس اكس ٢':'MSX2',
                    'ام اس اكس / ام اس اكس ٢':'MSX1|MSX2'}[row['system']]
        source = 'openMSX AX-370 / ax370_rom01.rom (5 bytes differ)'
        if row['archive_id']:
            source = 'https://sakhrarchives.com/index.php?route=product&id=' + row['archive_id'] + '&lang=ar'
        yield [row['title'], names[sha].split(' [')[0], platform, languages,
               row['year'], row['publisher'], row['rom_code'], row['archive_code'],
               sha, row['match'], source]


if __name__ == '__main__':
    # Emit a separate candidate file. Keep assigned identifiers through later edits.
    existing = Path('data/catalogue.csv')
    known = {r['sha1']:r for r in read(existing)} if existing.exists() else {}
    counters = [max((int(r[k][2:]) for r in known.values()), default=0) for k in FIELDS[:3]]
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow(FIELDS)
    for record in collect(Path(sys.argv[1])):
        previous = known.get(record[-3])
        if previous:
            ids = [previous[k] for k in FIELDS[:3]]
        else:
            counters = [i+1 for i in counters]
            ids = [f'{p}{i:06}' for p,i in zip(('AS','AR','AD'), counters)]
        writer.writerow(ids+record)
