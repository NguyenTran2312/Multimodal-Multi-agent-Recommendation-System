"""Acquire only five licensed, separately stored dev query photographs.

Selection is fixed before retrieval. This never inserts queries into the index.
Run `metadata` first, inspect provenance/licenses, then `download`.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import urllib.parse

from pilot_commons import ROOT, get, plain, save

OUT = ROOT / 'evaluation/dev10/image_queries'
SELECTION = [
    ('DEV-03', 2984849, 'banh_xeo'),
    ('DEV-04', 56763783, 'pho_ga'),
    ('DEV-05', 12742382, 'bun_bo_hue'),
    ('DEV-06', 112162, 'pho_ga'),
    ('DEV-07', 35194041, 'goi_cuon_tom_thit'),
]
LICENSES = {'CC BY-SA 2.0', 'CC BY 2.0', 'CC BY 3.0', 'CC0'}


def metadata():
    params = dict(action='query', format='json', pageids='|'.join(str(x[1]) for x in SELECTION),
                  prop='imageinfo|revisions', iiprop='url|extmetadata|size|sha1|metadata',
                  iiurlwidth=1280, rvprop='ids|timestamp|content', rvslots='main')
    url = 'https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(params)
    raw = json.loads(get(url))
    assert len(raw['query']['pages']) == 5
    save(OUT/'commons_metadata.json', dict(checked_at_utc=datetime.now(timezone.utc).isoformat(),
                                         api_url=url, response=raw))
    for case, pageid, concept in SELECTION:
        p = raw['query']['pages'][str(pageid)]
        i = p['imageinfo'][0]
        e = i['extmetadata']
        print(json.dumps(dict(case=case, concept=concept, title=p['title'],
                              license=plain(e['LicenseShortName']['value']),
                              author=plain(e['Artist']['value']),
                              description=plain(e.get('ImageDescription',{}).get('value')),
                              credit=plain(e.get('Credit',{}).get('value')),
                              date=plain(e.get('DateTimeOriginal',{}).get('value')),
                              thumbnail_bytes_unknown=True), ensure_ascii=False), flush=True)


def download():
    from PIL import Image
    raw = json.loads((OUT/'commons_metadata.json').read_text(encoding='utf-8'))
    gallery = json.loads((ROOT/'data/pilot_commons/manifest14.json').read_text(encoding='utf-8'))['assets']
    gallery_ids = {a['id'] for a in gallery}
    gallery_sha1 = {a['sha1'] for a in gallery}
    gallery_sha256 = {a['sha256'] for a in gallery}
    assets = []
    for case, pageid, concept in SELECTION:
        p = raw['response']['query']['pages'][str(pageid)]
        info = p['imageinfo'][0]
        e = info['extmetadata']
        license_name = plain(e['LicenseShortName']['value'])
        assert license_name in LICENSES, license_name
        assert e.get('LicenseUrl',{}).get('value') and e.get('Artist',{}).get('value')
        assert f'commons:{pageid}' not in gallery_ids
        assert info['sha1'] not in gallery_sha1
        relative = Path('evaluation/dev10/image_queries/images') / (case.lower()+'.jpg')
        path = ROOT/relative
        url = info.get('thumburl') or info['url']
        if path.exists():
            previous = json.loads((OUT/'manifest.json').read_text(encoding='utf-8'))
            saved = next(a for a in previous['assets'] if a['case_id']==case)
            assert saved['id'] == f'commons:{pageid}' and saved['download_url']==url, 'Stale query asset; inspect before replacing.'
            data = path.read_bytes()
            assert hashlib.sha256(data).hexdigest()==saved['sha256']
        else:
            data = get(url)
            assert 0 < len(data) <= 8_000_000
            with Image.open(io.BytesIO(data)) as img:
                assert img.format == 'JPEG'
                img.verify()
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(data)
        sha256 = hashlib.sha256(data).hexdigest()
        assert sha256 not in gallery_sha256
        with Image.open(io.BytesIO(data)) as img:
            width, height = img.size
        revision = p['revisions'][0]
        assets.append(dict(case_id=case, input_type='image' if case in {'DEV-03','DEV-04'} else 'combined',
                           id=f'commons:{pageid}', concept_id=concept, title=p['title'],
                           original_photo_family=f'commons-original:{pageid}',
                           path=relative.as_posix(), source_url=info['descriptionurl'],
                           description_revision=revision['revid'],
                           source_revision_url='https://commons.wikimedia.org/w/index.php?'+urllib.parse.urlencode(dict(title=p['title'],oldid=revision['revid'])),
                           original_url=info['url'], original_sha1=info['sha1'],
                           download_url=url, sha256=sha256, bytes=len(data), width=width, height=height,
                           license=license_name, license_url=e['LicenseUrl']['value'],
                           author=plain(e['Artist']['value']), artist_html=e['Artist']['value'],
                           credit_html=e.get('Credit',{}).get('value'),
                           description_html=e.get('ImageDescription',{}).get('value'),
                           date=plain(e.get('DateTimeOriginal',{}).get('value')),
                           modifications='Wikimedia-generated width-1280 thumbnail if original larger; no local image edits. CLIP preprocessing only in memory.',
                           selection_basis='Approved case intent, source identity, provenance and visual inspection; not selected by retrieval performance.',
                           indexed=False))
        print(f'{case}: {len(data)} bytes; {license_name}; {width}x{height}',flush=True)
    assert len({a['original_photo_family'] for a in assets}) == 5
    assert len({a['sha256'] for a in assets}) == 5
    save(OUT/'manifest.json',dict(created_at_utc=datetime.now(timezone.utc).isoformat(),
         metadata_checked_at_utc=raw['checked_at_utc'], query_only=True, paid_api_calls=0,
         selection_frozen_before_retrieval=True, assets=assets))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command',choices=['metadata','download'])
    args=parser.parse_args()
    metadata() if args.command=='metadata' else download()
