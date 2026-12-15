import hashlib
import importlib.util
import json
from pathlib import Path
import sys

import pytest

from evaluation.dev10.frozen_evaluation import ReadOnlyPool,score_rows,metrics_for


def judgment(label=2):
    return dict(concept_id='dish',candidate_id='approved-photo',label=label,reason='frozen evidence')


def candidate(item_id):
    return dict(id=item_id,record=dict(concept_id='dish',name='Dish'))


def test_different_photo_of_same_concept_is_unjudged_not_inherited_or_u():
    rows=score_rows([candidate('other-photo')],[judgment()])
    assert rows[0]['label'] is None and rows[0]['judgment_status']=='UNJUDGED_VARIANT'
    assert metrics_for('retrieval_only',rows,[judgment()])==(None,'UNJUDGED_RETURNED_VARIANT')


def test_frozen_u_survives_exact_version_lookup():
    rows=score_rows([candidate('approved-photo')],[judgment('U')])
    assert rows[0]['label']=='U'
    assert metrics_for('retrieval_only',rows,[judgment('U')])==(None,'U_IN_FROZEN_QRELS')


def test_unreturned_u_also_blocks_complete_ranking_metrics():
    qrels=[judgment(),dict(concept_id='unknown',candidate_id='x',label='U',reason='missing')]
    assert metrics_for('retrieval_only',score_rows([candidate('approved-photo')],qrels),qrels)[1]=='U_IN_FROZEN_QRELS'


def test_clarification_is_not_an_empty_completed_ranking():
    assert metrics_for('needs_clarification',[],[judgment()])==(None,'NEEDS_CONFIRMATION_NOT_A_COMPLETED_RANKING')


def test_zero_positive_qrels_use_abstention_not_divide_by_zero():
    assert metrics_for('no_match',[],[judgment(0)])==(None,'NO_POSITIVE_QREL_EVALUATE_ABSTENTION_SEPARATELY')


def test_complete_short_ranking_keeps_fixed_at_three_denominator():
    metrics,reason=metrics_for('retrieval_only',score_rows([candidate('approved-photo')],[judgment()]),[judgment()])
    assert reason=='COMPLETE_FROZEN_QRELS'
    assert metrics['precision_at_3']==pytest.approx(1/3)
    assert metrics['recall_at_3']==1 and metrics['ndcg_at_3']==1


def test_candidate_scope_is_applied_in_query_before_ranking_and_keeps_strict_where():
    class Collection:
        def get(self,**kwargs):return dict(ids=['approved-photo'],metadatas=[{'id':'approved-photo'}])
        def query(self,**kwargs):self.received=kwargs;return {'ids':[['approved-photo']]}
    col=Collection();view=ReadOnlyPool(col,{'approved-photo'})
    view.query(query_embeddings=[[1.,0.]],n_results=20,where={'serving_temperature':{'$eq':'cold'}})
    assert col.received['n_results']==1
    assert col.received['where']=={'$and':[{'id':{'$in':['approved-photo']}},{'serving_temperature':{'$eq':'cold'}}]}
    assert not hasattr(view,'upsert') and not hasattr(view,'delete')


def test_existing_freeze_is_verified_not_overwritten_and_detects_tampering(tmp_path,monkeypatch):
    scripts=Path(__file__).resolve().parents[1]/'scripts'
    monkeypatch.syspath_prepend(str(scripts))
    import freeze_dev10
    file=tmp_path/'qrels.json';file.write_text('approved',encoding='utf-8')
    manifest=tmp_path/'manifest.json'
    manifest.write_text(json.dumps({'files_sha256':{'qrels.json':hashlib.sha256(file.read_bytes()).hexdigest()}}),encoding='utf-8')
    original=manifest.read_bytes()
    monkeypatch.setattr(freeze_dev10,'OUT',tmp_path)
    freeze_dev10.freeze()
    assert manifest.read_bytes()==original and file.read_text(encoding='utf-8')=='approved'
    file.write_text('modified',encoding='utf-8')
    with pytest.raises(AssertionError):freeze_dev10.verify()
