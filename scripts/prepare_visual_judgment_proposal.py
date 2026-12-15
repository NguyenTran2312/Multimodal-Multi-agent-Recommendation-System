"""Evidence + human-review proposal only; never changes catalog/index or rankings."""
from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import re

from pilot_commons import ROOT, get, save
from add_recipe_evidence import readable

OUT=ROOT/'evaluation/dev10/visual_proposal'


def build():
    url='https://chinsu.com/blog/goi-cuon-recipe'
    payload=get(url)
    text=readable(payload.decode('utf-8',errors='replace')).casefold()
    required=['room temperature','pre-rolled','cut longer rolls','individual bowls','shrimp halves']
    assert all(x in text for x in required),'Source changed; review again.'
    evidence=dict(id='DEV07-R10-PRESENTATION',checked_at_utc=datetime.now(timezone.utc).isoformat(),
        source_url=url,source_fetch_sha256=hashlib.sha256(payload).hexdigest(),
        record_reference='recipe_profile_10',scope='pre-rolled serving option of this recipe, not any Commons photograph',
        assertions=[
            dict(attribute='serving_temperature',value='room_temperature',section='Recipe overview / recipe card'),
            dict(attribute='dish_form',value='roll',section='Step 7'),
            dict(attribute='visible_filling',value='shrimp placed near outer wrapper',section='Step 7'),
            dict(attribute='serving_arrangement',value='pre-rolled option; long rolls may be cut in half; individual sauce bowls',section='Assembly and serving')],
        evidence_type='written primary-source recipe presentation',
        source_image_url='https://s3-hcmc02.higiocloud.vn/chinsu/serving_goi_cuon_with_peanut_sauce_9ab723cffa.jpg',
        source_image_pixels_verified=False,source_image_redistribution_license='not established',
        source_image_downloaded=False,source_image_indexed=False,
        photo_temperature_transfer_allowed=False,
        rights='Independently worded factual assertions and citations only; no article prose, recipe steps/quantities or article images copied.',
        closes='Same-recipe written evidence for form, serving arrangement and room-temperature service.',
        remaining='No licensed, verified same-version image is linked in the production index; existing Commons photo temperature remains unknown.',
        proposed_recipe_label=dict(case_id='DEV-07',label=2,status='CONDITIONAL_SCOPE_PROPOSAL_NOT_APPROVED',
            condition='Approve written presentation evidence and the pre-rolled recipe serving option as the candidate representation; this does not label the Commons photo 2.'))
    save(OUT/'dev07_recipe_evidence.json',evidence)

    gallery=json.loads((ROOT/'data/pilot_commons/manifest14.json').read_text(encoding='utf-8'))['assets']
    catalog=json.loads((ROOT/'data/pilot_commons/catalog14.json').read_text(encoding='utf-8'))
    records=[json.loads(x) for x in (ROOT/'data/normalized/dishes.jsonl').read_text(encoding='utf-8').splitlines()]
    representatives={}
    for asset in gallery:representatives.setdefault(asset['concept_id'],asset)
    cases=json.loads((ROOT/'evaluation/dev10/image_queries/prepared_cases.json').read_text(encoding='utf-8'))['cases']
    assert [c['id'] for c in cases]==['DEV-03','DEV-04','DEV-05','DEV-06','DEV-07']
    # Manually authored proposed judgments from source/pixel inspection. No ranking
    # scores or runtime outputs are loaded by this proposal builder.
    labels={
        'pho_bo':[0,2,2,2,0], 'pho_ga':[0,2,2,0,0],
        'bun_bo_hue':[0,2,2,2,0], 'bun_rieu_cua':[0,2,2,2,0],
        'hu_tieu_nam_vang_nuoc':[0,2,2,2,0], 'mi_quang':[0,0,1,2,0],
        'cao_lau':[0,0,1,2,0], 'bun_cha':[0,'U','U','U',0],
        'bun_thit_nuong':[0,0,1,2,0], 'goi_cuon_tom_thit':[0,0,0,0,'U'],
        'banh_cuon_nhan_thit':[0,0,0,0,'U'], 'banh_xeo':[2,0,0,0,0],
        'com_tam_suon':[0,0,0,0,0], 'banh_mi_kep':[0,0,0,0,0]}
    features={
        'pho_bo':'Deep bowl with broth, pale flat noodles, meat slices and herbs; source identifies beef pho.',
        'pho_ga':'Broth bowl, white noodles, pale meat/skin and herbs; source identifies chicken pho.',
        'bun_bo_hue':'Broth bowl with noodles, meat/balls and herbs; source identifies bun bo hue.',
        'bun_rieu_cua':'Broth bowl with noodles, mixed toppings and herbs; source identifies bun rieu cua.',
        'hu_tieu_nam_vang_nuoc':'Broth bowl with pale noodles, meat and greens; source identifies Nam Vang hu tieu soup.',
        'mi_quang':'Shallow noodle bowl with mixed toppings, herbs/sprouts and crackers; amount of liquid does not establish soup category.',
        'cao_lau':'Noodle bowl with large meat slices, greens and crunchy toppings; not an immersed-broth presentation.',
        'bun_cha':'Photograph shows grilled meat in a small sauce bowl. Current source/description does not independently confirm a noodle portion for this pictured variant; do not use the previously derived dish_form field as independent evidence.',
        'bun_thit_nuong':'White vermicelli and grilled meat with vegetables; source explicitly identifies rice vermicelli and pork. No evidence of a noodle soup.',
        'goi_cuon_tom_thit':'Translucent cylindrical rolls grouped on a plate with dipping sauce. Source identifies shrimp and pork; serving temperature unknown for this image.',
        'banh_cuon_nhan_thit':'Grouped pale rolled/folded rice sheets with minced-pork filling on a plate; serving temperature unknown.',
        'banh_xeo':'Yellow folded thin pancake, leafy greens and a plate; source confirms banh xeo.',
        'com_tam_suon':'Rice mound with grilled meat and sides on a plate; not pancake, noodle bowl or grouped rolls.',
        'banh_mi_kep':'Filled elongated bread loaf; not pancake, noodle bowl or grouped rice-paper rolls.'}
    reason={
        'DEV-03':{2:'Folded yellow pancake with exposed filling/greens and plated presentation meets the structural visual need.',0:'Known main food structure differs from the folded-pancake query; common plate/greens/color is insufficient.'},
        'DEV-04':{2:'Broth-noodle bowl with meat and herbs meets the main visual family; exact chicken identity was not requested.',0:'Known dry/shallow noodle or non-noodle structure does not meet the immersed broth-noodle bowl visual criterion.','U':'This source/picture shows meat and sauce but does not verify a noodle portion for this variant.'},
        'DEV-05':{2:'Noodles, meat/greens and bowl layout meet the visual need; soup preference is supported.',1:'Noodle bowl and toppings meet the visual need; soup preference is unsupported (Mi Quang/Cao Lau) or not met (bun thit nuong).',0:'The main food structure/layout differs from the query noodle bowl.','U':'No variant-specific noodle-portion evidence to decide the proposed main visual need.'},
        'DEV-06':{2:'Source/visible evidence supports a noodle dish and candidate identity differs from query pho_ga.',0:'Candidate is the excluded pho_ga concept or has a known non-noodle dish form.','U':'Candidate concept differs, but source/picture does not independently verify a noodle portion in this pictured variant.'},
        'DEV-07':{0:'Known primary food structure is not grouped rolled portions on a plate, so main visual mismatch takes precedence over unknown temperature.','U':'Grouped roll presentation is supported, but serving temperature of this photographed variant is unknown.'}}
    judgments=[]; candidate_rows=[]
    for concept in catalog:
        cid=concept['concept_id'];asset=representatives[cid]
        record=next(r for r in records if r['id']==asset['id'])
        candidate_rows.append(dict(concept_id=cid,name_vi=concept['name_vi'],representative_id=asset['id'],
             image_path=asset['path'],image_sha256=asset['sha256'],source_url=asset['source_url'],
             evidence_scope='pictured_variant',visible_or_source_features=features[cid],
             serving_temperature=None,soup_status=record.get('is_soup'),
             exception='bun_cha noodle portion requires independent confirmation' if cid=='bun_cha' else None))
        for i,case in enumerate(cases):
            label=labels[cid][i]
            judgments.append(dict(case_id=case['id'],concept_id=cid,candidate_id=asset['id'],
                candidate_scope='pictured_variant',label=label,reason=reason[case['id']][label],
                evidence_refs=[dict(query_image=case['image'],query_sha256=case['image_sha256']),
                               dict(candidate_image=asset['path'],candidate_sha256=asset['sha256'],source_url=asset['source_url'])]))
    save(OUT/'candidate_evidence.json',dict(status='DRAFT_FOR_USER_REVIEW',representatives=candidate_rows))
    save(OUT/'proposed_judgments.json',dict(status='DRAFT_NOT_APPROVED_NOT_FROZEN',annotator='assistant source/pixel review',
        ranking_blind=False,ranking_note='Earlier dev rankings have already been seen; these are not independent human or held-out labels. All 14 concepts are covered, not just returned hits.',
        candidate_unit='one fixed existing gallery photo variant per concept, same across five cases',
        rubric='approved 0/1/2/U; image-only cases have no invented soft preferences; U never converted to zero',
        query_text_unchanged=True,production_data_changed=False,index_changed=False,
        label_counts=dict(Counter(str(j['label']) for j in judgments)),judgments=judgments,
        separate_recipe_scope_proposal=evidence['proposed_recipe_label']))
    print(json.dumps(dict(judgments=len(judgments),counts=dict(Counter(str(j['label']) for j in judgments)),
                          production_or_index_changed=False,paid_api_calls=0),ensure_ascii=False))


if __name__=='__main__':build()
