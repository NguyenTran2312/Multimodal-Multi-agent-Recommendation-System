"""Bounded metadata discovery, no image downloads; review before selection."""
import json
import urllib.parse
import urllib.error
import time
from pathlib import Path
from pilot_commons import DATA, get, plain, save

catalog = json.loads((DATA / 'catalog14.json').read_text(encoding='utf-8'))
existing = {'pho_bo', 'banh_mi_kep'}

def discover(concept):
    cache = DATA / 'discovery' / (concept['concept_id'] + '.json')
    params = dict(action='query', format='json', generator='search', gsrsearch=concept['search'],
                  gsrnamespace=6, gsrlimit=6, prop='imageinfo', iiprop='url|extmetadata|size|sha1')
    url = 'https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(params)
    if cache.exists():
        pages = json.loads(cache.read_text(encoding='utf-8'))['pages']
    else:
        for attempt in range(4):
            try:
                payload = json.loads(get(url))
                break
            except urllib.error.HTTPError as exc:
                if exc.code != 429 or attempt == 3:
                    raise
                delay = max(5, int(exc.headers.get('Retry-After', 20)))
                print(f'Commons rate limit; waiting {delay}s', flush=True)
                remaining = delay
                while remaining:
                    interval = min(45, remaining)
                    time.sleep(interval)
                    remaining -= interval
        pages = list(payload.get('query', {}).get('pages', {}).values())
        save(cache, dict(api_url=url, pages=pages))
        time.sleep(2)
    rows = []
    for p in sorted(pages, key=lambda p:p.get('index', 100)):
        info = p.get('imageinfo', [{}])[0]
        meta = info.get('extmetadata', {})
        rows.append(dict(pageid=p.get('pageid'), title=p['title'], bytes=info.get('size'),
                         license=meta.get('LicenseShortName', {}).get('value'),
                         description=plain(meta.get('ImageDescription', {}).get('value'))[:1300]))
    return dict(concept_id=concept['concept_id'], candidates=rows)

if __name__ == '__main__':
    rows = []
    for concept in [c for c in catalog if c['concept_id'] not in existing]:
        row = discover(concept)
        rows.append(row)
        save(DATA / 'discovery_summary.json', rows)
        print(json.dumps(row, ensure_ascii=False), flush=True)
