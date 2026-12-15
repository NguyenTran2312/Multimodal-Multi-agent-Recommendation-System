"""Acquire the reviewed 12 additional Commons photos, preserving the first pilot."""
from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path

from PIL import Image

from pilot_commons import DATA, ROOT, get, plain, save
from src.data.models import FoodDocument

# Reviewed selection: explicit source title/description, not search-result rank.
# Ingredients below are positive partial assertions, never a complete recipe.
SELECTED = [
    ("pho_ga", 76066247, ["chicken"], False, "Source description identifies chicken pho."),
    ("bun_bo_hue", 95980795, ["beef balls", "tendons"], False, "Source description explicitly identifies beef balls and tendons."),
    ("bun_rieu_cua", 10730598, ["crab"], False, "Source title and description identify crab bun rieu served in broth."),
    ("hu_tieu_nam_vang_nuoc", 89820376, ["meat (giò)"], False, "Source identifies Nam Vang hu tieu with gio. Visual inspection confirms broth and bone-in meat; exact meat species and full recipe are not asserted."),
    ("mi_quang", 119843025, ["pork", "shrimp"], False, "Source description explicitly identifies Mi Quang with pork and shrimp."),
    ("cao_lau", 10823964, ["pork"], False, "Source title identifies Cao Lau; description explicitly identifies pork."),
    ("bun_cha", 10730767, ["meat"], False, "Source title identifies bun cha; description explicitly identifies grilled meat. Exact meat species is not separately asserted."),
    ("bun_thit_nuong", 17065497, ["pork"], False, "Source description explicitly identifies barbecued pork on rice vermicelli."),
    ("goi_cuon_tom_thit", 26890179, ["shrimp", "pork"], False, "Source description explicitly identifies summer rolls with BOTH shrimp and pork."),
    ("banh_cuon_nhan_thit", 35190579, ["pork"], False, "Source title/description explicitly identify minced-pork rice rolls."),
    ("banh_xeo", 149678602, ["pork sausage", "shrimp"], False, "Source title explicitly identifies banh xeo with pork sausage and shrimp; this applies only to this pictured variant."),
    ("com_tam_suon", 4277475, ["pork chop"], False, "Source title identifies com tam suon bi cha; description explicitly identifies a pork chop."),
]


def acquire():
    catalog = {c['concept_id']: c for c in json.loads((DATA / 'catalog14.json').read_text(encoding='utf-8'))}
    pages = {}
    for path in sorted((DATA / 'discovery').glob('*.json')):
        for page in json.loads(path.read_text(encoding='utf-8')).get('pages', []):
            pages[page['pageid']] = page
    initial_manifest = json.loads((DATA / 'manifest.json').read_text(encoding='utf-8'))
    baseline = DATA / 'dishes_baseline4.jsonl'
    if not baseline.exists():
        baseline.write_bytes((ROOT / 'data/normalized/dishes.jsonl').read_bytes())
    documents = [json.loads(line) for line in baseline.read_text(encoding='utf-8').splitlines() if line.strip()]
    assets = initial_manifest['assets']
    # Existing source identities explicitly name beef/pork. Do not propagate this
    # to every banh mi filling or every recipe under the concept.
    original_ingredients = {'commons:3516663': ['beef'], 'commons:130623310': ['beef'], 'commons:86440425': ['pork']}
    for record in documents:
        partial = original_ingredients.get(record['id'], [])
        record.update(ingredients=partial, vegetarian=False if partial else None,
                      ingredients_complete=False,
                      dietary_evidence=record['source_url'] if partial else 'unknown')
        record['property_evidence'] = {
            'name': {'status': 'verified', 'source': record['source_url'], 'basis': 'Source title/description identifies dish.'},
            'ingredients': {'status': 'partial' if partial else 'unknown', 'source': record['source_url'] if partial else None},
            'vegetarian': {'status': 'verified_false' if partial else 'unknown', 'source': record['source_url'] if partial else None},
            'price_location_allergens_temperature': {'status': 'unknown'},
        }
    allowed = {'CC0', 'CC BY 2.0', 'CC BY 3.0', 'CC BY 4.0', 'CC BY-SA 2.0', 'CC BY-SA 3.0', 'CC BY-SA 4.0'}
    attribution = ['# Attribution — 14-concept Commons pilot', '',
                   '16 photographs: 4 from the first pilot and 12 additions. Fourteen are original files; two are standard 960px Wikimedia thumbnails. Each photo keeps its individual license. See each entry for resize notices; CLIP preprocessing is in memory only.', '',
                   'Names/aliases/scopes come from the approved concept design. Handwritten captions/mapping are CC0-1.0. Ingredient assertions are partial and source-specific; omitted ingredients, dietary status, allergens, price and serving temperature are not inferred.', '']
    for concept_id, pageid, ingredients, vegetarian, rationale in SELECTED:
        concept = catalog[concept_id]
        page = pages[pageid]
        info = page['imageinfo'][0]
        meta = info['extmetadata']
        license_name = meta['LicenseShortName']['value']
        license_url = meta.get('LicenseUrl', {}).get('value')
        pd_evidence = None
        if license_name == 'Public domain' and pageid == 89820376:
            pd_evidence = json.loads((DATA / 'discovery/hu_tieu_license_wikitext.json').read_text(encoding='utf-8'))
            text = pd_evidence['response']['query']['pages'][str(pageid)]['revisions'][0]['slots']['main']['*']
            assert '{{PD-self}}' in text and '{{own}}' in text
            license_name = 'Public domain (PD-self)'
            license_url = 'https://commons.wikimedia.org/wiki/Template:PD-self'
        else:
            assert license_name in allowed and license_url and 'creativecommons.org/' in license_url
        assert plain(meta.get('Artist', {}).get('value'))
        relative = Path('data/pilot_commons/images') / f'commons_{pageid}.jpg'
        target = ROOT / relative
        thumbnail = pageid in {149678602, 4277475}
        download_url = info['thumburl'] if thumbnail else info['url']
        payload = target.read_bytes() if target.exists() else get(download_url.split('?')[0])
        if not thumbnail:
            assert len(payload) == info['size'] and hashlib.sha1(payload).hexdigest() == info['sha1'], page['title']
        target.write_bytes(payload)
        with Image.open(target) as image:
            width, height = image.size
            image.verify()
        if thumbnail:
            assert (width, height) == (info['thumbwidth'], info['thumbheight'])
        modifications = 'Wikimedia-generated 960px resized thumbnail; no further file edits' if thumbnail else 'None; CLIP preprocessing only in memory'
        source_url = info['descriptionurl']
        record = FoodDocument(id=f'commons:{pageid}', entity_type='dish', name=concept['name_vi'],
                              name_vi=concept['name_vi'], name_en=concept['name_en'],
                              dish_tags=concept['aliases'], ingredients=ingredients, vegetarian=vegetarian,
                              description=f"{concept['name_vi']} / {concept['name_en']}. {rationale}",
                              source_dataset='Wikimedia Commons', source_id=page['title'],
                              image_path=relative.as_posix(), image_url=download_url).model_dump()
        record.update(concept_id=concept_id, source_url=source_url, author=plain(meta['Artist']['value']),
                      license=license_name, license_url=license_url, ingredients_complete=False,
                      dietary_evidence=source_url if vegetarian is not None else 'unknown',
                      scope=concept['scope'],
                      property_evidence={
                          'name_and_concept': {'status': 'verified', 'source': source_url, 'basis': rationale},
                          'ingredients': {'status': 'partial' if ingredients else 'unknown', 'source': source_url if ingredients else None},
                          'vegetarian': {'status': 'verified_false' if vegetarian is False else 'unknown', 'source': source_url if vegetarian is not None else None},
                          'price_location_allergens_temperature': {'status': 'unknown'},
                      })
        documents.append(record)
        assets.append(dict(id=record['id'], concept_id=concept_id, title=page['title'], source_url=source_url,
                           download_url=download_url, original_url=info['url'], path=relative.as_posix(), bytes=len(payload),
                           sha1=hashlib.sha1(payload).hexdigest(), source_original_sha1=info['sha1'],
                           sha256=hashlib.sha256(payload).hexdigest(), width=width, height=height,
                           license=license_name, license_url=license_url,
                           author=record['author'], artist_html=meta['Artist']['value'],
                           credit_html=meta.get('Credit', {}).get('value'), description_html=meta.get('ImageDescription', {}).get('value'),
                           identity_evidence=rationale, ingredients=ingredients, ingredients_complete=False,
                           vegetarian=vegetarian, pd_evidence_file='discovery/hu_tieu_license_wikitext.json' if pd_evidence else None,
                           modifications=modifications))
        print(f"{concept_id}: {page['title']}; {license_name}; {len(payload)} bytes", flush=True)
        time.sleep(1)
    assert len({r['id'] for r in documents}) == len(documents) == 16
    assert {r['concept_id'] for r in documents} == set(catalog)
    assert len({a['sha256'] for a in assets}) == 16
    for record in documents:
        FoodDocument.model_validate(record)
    for asset in assets:
        attribution.extend([f"## {asset['title']}", f"Concept: {asset['concept_id']}",
                            f"Author: {asset['author']}", f"Source: {asset['source_url']}",
                            f"License/rights: [{asset['license']}]({asset['license_url']})",
                            f"Original author and credit markup: {asset['artist_html']} | {asset.get('credit_html') or ''}",
                            f"Local file: {asset['path']}",
                            f"Changes: {asset.get('modifications', 'None')}. Retain attribution and applicable license; adaptations of ShareAlike photos must follow the applicable ShareAlike terms.", ''])
    save(DATA / 'manifest14.json', dict(assets=assets, record_count=16, concept_count=14,
                                      acquired_at_utc=__import__('datetime').datetime.now(__import__('datetime').timezone.utc).isoformat()))
    (DATA / 'ATTRIBUTION14.md').write_text('\n'.join(attribution), encoding='utf-8')
    normalized = ROOT / 'data/normalized/dishes.jsonl'
    normalized.write_text(''.join(json.dumps(record, ensure_ascii=False) + '\n' for record in documents), encoding='utf-8')
    print('Validated 16 image-level records covering exactly 14 approved concepts.', flush=True)


if __name__ == '__main__':
    acquire()
