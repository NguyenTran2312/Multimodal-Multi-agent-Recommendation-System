"""Freeze approved visual labels + versioned text evidence before new ranking.

The bundle is immutable by convention: subsequent calls verify checksums only.
User approval covers the 70 visual labels/criteria; the 70 existing text labels
retain their assistant/evidence provenance. DEV-07 recipe=2 stays separate.
"""
from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import shutil

from pilot_commons import ROOT,save

OUT=ROOT/'evaluation/dev10/frozen_v1'


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def read(path):return json.loads(path.read_text(encoding='utf-8'))


def verify():
    manifest=read(OUT/'manifest.json')
    for p,h in manifest['files_sha256'].items():assert sha(OUT/p)==h,p
    print('Frozen dev10/v1 verified: '+sha(OUT/'manifest.json'),flush=True)
    return manifest


def freeze():
    if (OUT/'manifest.json').exists():return verify()
    assert not OUT.exists(),'Partial freeze directory exists; inspect rather than overwrite.'
    proposal=ROOT/'evaluation/dev10/visual_proposal'
    visual=read(proposal/'proposed_judgments.json')
    assert len(visual['judgments'])==70
    assert len({(j['case_id'],j['concept_id']) for j in visual['judgments']})==70
    assert Counter(str(j['label']) for j in visual['judgments'])==Counter({'0':44,'2':18,'1':3,'U':5})
    timestamp=datetime.now(timezone.utc).isoformat()
    catalog=read(ROOT/'data/pilot_commons/catalog14.json')
    normalized=[json.loads(x) for x in (ROOT/'data/normalized/dishes.jsonl').read_text(encoding='utf-8').splitlines()]
    by_id={r['id']:r for r in normalized}
    cases=read(ROOT/'evaluation/dev10/cases.json')
    images={c['id']:c for c in read(ROOT/'evaluation/dev10/image_queries/prepared_cases.json')['cases']}
    active=[]
    for c in cases:
        row={k:c[k] for k in ['id','input_type','query','main','hard','soft']}
        row['query_image']=images[c['id']]['image'] if c['id'] in images else None
        row['query_image_sha256']=sha(ROOT/row['query_image']) if row['query_image'] else None
        row['confirmed_image_concept']=None
        active.append(row)
    reps={c['concept_id']:c for c in read(proposal/'candidate_evidence.json')['representatives']}
    for j in visual['judgments']:
        assert j['candidate_id']==reps[j['concept_id']]['representative_id']
        for e in j['evidence_refs']:
            if 'query_image' in e:assert sha(ROOT/e['query_image'])==e['query_sha256']
            if 'candidate_image' in e:assert sha(ROOT/e['candidate_image'])==e['candidate_sha256']
    text=read(ROOT/'evaluation/dev10/repair/judgments.json')
    text_evidence=read(ROOT/'evaluation/dev10/repair/representative_evidence.json')
    from evaluation.dev10.evaluate import grade
    from scripts.evaluate_dev_text_repair import facts
    text_rows=[]
    for c in cases:
        if c['input_type']!='text':continue
        for concept in catalog:
            cid=concept['concept_id'];ev=text_evidence[cid];record=by_id[ev['representative_id']]
            label,reason=grade(c,facts(record))
            assert label==text['labels'][c['id']][cid]
            text_rows.append(dict(case_id=c['id'],concept_id=cid,candidate_id=record['id'],
                candidate_scope=record.get('evidence_scope'),label=label,reason=reason,
                evidence=ev,approval='existing assistant evidence-based text labels, not newly user-reviewed labels'))
    OUT.mkdir(parents=True)
    snapshots={
        'source_visual_proposal.json':proposal/'proposed_judgments.json',
        'source_candidate_evidence.json':proposal/'candidate_evidence.json',
        'source_criteria_proposal.md':ROOT/'docs/review/DEV_VISUAL_RELEVANCE_PROPOSAL.md',
        'source_recipe_evidence.json':proposal/'dev07_recipe_evidence.json',
        'source_text_judgments.json':ROOT/'evaluation/dev10/repair/judgments.json',
        'source_text_evidence.json':ROOT/'evaluation/dev10/repair/representative_evidence.json',
        'source_cases.json':ROOT/'evaluation/dev10/cases.json'}
    for name,source in snapshots.items():shutil.copyfile(source,OUT/name)
    save(OUT/'qrels_visual.json',dict(version='dev10-v1',status='USER_APPROVED_FROZEN',
        frozen_at_utc=timestamp,ranking_blind=False,
        approval='User explicitly approved visual criteria and these 70 labels; DEV-07 recipe=2 remains separate.',
        judgments=visual['judgments']))
    save(OUT/'qrels_text.json',dict(version='dev10-v1',status='FROZEN_EXISTING_TEXT_EVIDENCE_LABELS',
        frozen_at_utc=timestamp,provenance='Previous assistant source-based text judgments; not covered by the new 70-label visual approval.',
        judgments=text_rows))
    separate=read(proposal/'dev07_recipe_evidence.json')
    save(OUT/'separate_recipe_label.json',dict(status='USER_APPROVED_TO_KEEP_SEPARATE',
        case_id='DEV-07',candidate_id='recipe_profile_10',concept_id='goi_cuon_tom_thit',label=2,
        candidate_scope='recipe pre-rolled serving option; written source presentation',
        included_in_main_qrels=False,included_in_main_metrics=False,evidence=separate))
    save(OUT/'cases.json',dict(version='dev10-v1',cases=active))
    pools={}
    for c in active:
        rows=text_rows if c['input_type']=='text' else visual['judgments']
        pools[c['id']]={j['concept_id']:j['candidate_id'] for j in rows if j['case_id']==c['id']}
        assert len(pools[c['id']])==14
    save(OUT/'candidate_pools.json',pools)
    source_hashes={p.relative_to(ROOT).as_posix():sha(p) for p in (ROOT/'src').rglob('*.py')}
    manifest=dict(version='dev10-v1',frozen_at_utc=timestamp,
        user_approval_quote='Tôi duyệt tiêu chí thị giác và 70 nhãn dev, giữ recipe DEV-07 = 2 tách riêng.',
        visual_approved_judgments=70,text_existing_evidence_judgments=70,
        main_judgments=140,separate_recipe_judgments=1,
        main_label_counts=dict(Counter(str(j['label']) for j in visual['judgments']+text_rows)),
        candidate_scope='14 designated representatives per case; visual uses fixed gallery variants; text uses three recipe profiles and eleven photo representatives.',
        source_sha256=source_hashes,normalized_data_sha256=sha(ROOT/'data/normalized/dishes.jsonl'),
        files_sha256={p.relative_to(OUT).as_posix():sha(p) for p in OUT.rglob('*') if p.is_file()},
        no_new_labels_after_ranking=True,held_out_used=False)
    save(OUT/'manifest.json',manifest)
    return verify()


if __name__=='__main__':freeze()
