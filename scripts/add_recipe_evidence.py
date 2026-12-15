"""Add cited factual recipe profiles; no third-party photos or recipes copied."""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import html
import json
from pathlib import Path
import re
import urllib.parse

from pilot_commons import ROOT, get, save
from src.data.models import FoodDocument

OUT = ROOT / 'data/recipe_profiles'


def readable(raw):
    text = re.sub(r'<(script|style)\b[^>]*>.*?</\1>', ' ', raw, flags=re.S | re.I)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', text)))


def main():
    path = ROOT / 'data/normalized/dishes.jsonl'
    baseline = OUT / 'dishes_before_profiles.jsonl'
    if not baseline.exists():
        baseline.parent.mkdir(parents=True, exist_ok=True)
        baseline.write_bytes(path.read_bytes())
    records = [json.loads(line) for line in baseline.read_text(encoding='utf-8').splitlines() if line.strip()]
    assert len(records) == 16
    catalog = json.loads((ROOT / 'data/pilot_commons/catalog14.json').read_text(encoding='utf-8'))
    concepts = {c['concept_id']: c for c in catalog}
    review = json.loads((ROOT / 'data/pilot_commons/visual_review14.json').read_text(encoding='utf-8'))
    soups = {'pho_bo', 'pho_ga', 'bun_bo_hue', 'bun_rieu_cua', 'hu_tieu_nam_vang_nuoc'}
    low_broth = {'mi_quang', 'cao_lau'}
    forms = {'goi_cuon_tom_thit':'roll', 'banh_cuon_nhan_thit':'roll', 'banh_xeo':'pancake',
             'com_tam_suon':'rice', 'banh_mi_kep':'sandwich'}
    for record in records:
        cid = record['concept_id']
        record.update(dish_form='noodle_soup' if cid in soups else forms.get(cid, 'noodle_dish'),
                      is_soup=True if cid in soups else None if cid in low_broth else False,
                      serving_temperature=None, low_spice_confirmed=None, light_meal_fit=None,
                      delicate_flavor=None, evidence_scope='pictured_variant', recipe_profile_id=None)
        record.setdefault('property_evidence', {})['dish_form'] = dict(
            source=record['source_url'], visual_review='data/pilot_commons/visual_review14.json',
            status='verified_shape', note='Small-broth soup classification remains unknown for Mi Quang/Cao lau.')

    params = dict(action='query', format='json', revids='4518483', prop='revisions', rvprop='ids|timestamp|content', rvslots='main')
    api = 'https://en.wikibooks.org/w/api.php?' + urllib.parse.urlencode(params)
    raw = get(api)
    pages = json.loads(raw)['query']['pages']
    page = next(iter(pages.values())); rev = page['revisions'][0]
    wiki = rev['slots']['main']['*']
    assert page['title'] == 'Cookbook:Phở Bò (Vietnamese Beef Noodle Soup)' and rev['revid'] == 4518483
    assert 'keep it boiling hot' in wiki and 'serve immediately' in wiki and 'flat rice noodles' in wiki
    wiki_url = 'https://en.wikibooks.org/w/index.php?title=Cookbook:Ph%E1%BB%9F_B%C3%B2_%28Vietnamese_Beef_Noodle_Soup%29&oldid=4518483'
    profiles = [dict(id='recipe_profile_01', concept_id='pho_bo', source=wiki_url,
        source_title=page['title'], source_revision=4518483, source_timestamp=rev['timestamp'],
        fetch_sha256=hashlib.sha256(raw).hexdigest(), section='Ingredients / Serving; Procedure 4–5',
        attributes=dict(dish_form='noodle_soup', is_soup=True, serving_temperature='hot'),
        summary='Phiên bản recipe phở bò: sợi phở với nước dùng nóng, phục vụ ngay. Vị thanh và mức cay chưa được xác nhận.',
        rights='Own factual summary; Wikimedia source attribution retained; no recipe images copied.')]
    specs = [
        ('recipe_profile_03', 'bun_bo_hue', 'https://chinsu.com/blog/bun-bo-hue-recipe',
         ['hot broth', 'serve immediately', 'round rice noodles'], 'Ingredients; Step 11: Assemble the Bowl',
         dict(dish_form='noodle_soup', is_soup=True, serving_temperature='hot'),
         'Phiên bản recipe bún bò Huế: bún và nước dùng nóng, phục vụ ngay. Chưa có xác nhận ít cay hoặc vị thanh.'),
        ('recipe_profile_10', 'goi_cuon_tom_thit', 'https://chinsu.com/blog/goi-cuon-recipe',
         ['room temperature', 'light meal', 'pork', 'shrimp'], 'Introduction; What Is Goi Cuon?; Serving',
         dict(dish_form='roll', is_soup=False, serving_temperature='room_temperature', light_meal_fit=True),
         'Phiên bản recipe gỏi cuốn có tôm và thịt heo: dạng cuốn, phục vụ nhiệt độ phòng, dùng làm bữa nhẹ.')]
    for pid, cid, url, required, section, attributes, summary in specs:
        payload = get(url); text = readable(payload.decode('utf-8', errors='replace')).casefold()
        assert all(term in text for term in required), f'Source changed or could not be verified: {url}'
        profiles.append(dict(id=pid, concept_id=cid, source=url, source_title=url.rsplit('/',1)[-1],
            fetch_sha256=hashlib.sha256(payload).hexdigest(), section=section, attributes=attributes,
            summary=summary, rights='Own factual assertions/paraphrase and link only; no article prose, steps or images redistributed.'))
    for profile in profiles:
        concept = concepts[profile['concept_id']]
        record = FoodDocument(id=profile['id'], entity_type='dish', name=concept['name_vi'],
            name_vi=concept['name_vi'], name_en=concept['name_en'], dish_tags=concept['aliases'],
            description=profile['summary'], vegetarian=False, source_dataset='Reviewed recipe facts',
            source_id=profile['source'], split='unknown').model_dump()
        record.update(concept_id=profile['concept_id'], recipe_profile_id=profile['id'],
            evidence_scope='recipe_version', source_url=profile['source'],
            source_section=profile['section'], source_fetch_sha256=profile['fetch_sha256'],
            source_rights_note=profile['rights'], low_spice_confirmed=None, delicate_flavor=None,
            light_meal_fit=None, ingredients_complete=False, **{k:v for k,v in profile['attributes'].items() if k!='light_meal_fit'})
        if 'light_meal_fit' in profile['attributes']:
            record['light_meal_fit'] = profile['attributes']['light_meal_fit']
        record['property_evidence'] = {key:dict(status='verified', source=profile['source'],
            section=profile['section'], scope=profile['id']) for key in profile['attributes']}
        record['property_evidence']['low_spice_confirmed'] = dict(status='unknown')
        record['property_evidence']['delicate_flavor'] = dict(status='unknown')
        records.append(record)
    assert len(records) == 19 and len({r['concept_id'] for r in records}) == 14
    for record in records:
        FoodDocument.model_validate(record)
    save(OUT / 'profiles.json', dict(checked_at_utc=datetime.now(timezone.utc).isoformat(), profiles=profiles,
                                   photo_assertions_separate=True, article_images_copied=False))
    path.write_text(''.join(json.dumps(r, ensure_ascii=False)+'\n' for r in records), encoding='utf-8')
    print('Wrote 19 dish records / 14 concepts: 16 photo variants + 3 separately scoped recipe profiles.', flush=True)


if __name__ == '__main__':
    main()
