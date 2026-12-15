import math

import pytest
from PIL import Image

from src.retrieval.image_query import FORM_PROMPTS,ImageQueryClarification,filter_image_only_form
from src.ui.chatbot import retrieve_candidates,format_workflow_result
from src.agents.schemas import UserPreferences


class Embedder:
    def __init__(self,form='pancake',ambiguous=False):
        self.form=form;self.ambiguous=ambiguous
    def embed_text(self,prompt):
        form=next(k for k,v in FORM_PROMPTS.items() if prompt in v)
        keys=list(FORM_PROMPTS)
        return [float(i==keys.index(form)) for i in range(len(keys))]
    def embed_images(self,images):
        keys=list(FORM_PROMPTS)
        result=[float(i==keys.index(self.form)) for i in range(len(keys))]
        if self.ambiguous:result[(keys.index(self.form)+1)%len(keys)]=1.
        return [result]


def row(item_id,form,distance):
    return dict(id=item_id,record=dict(concept_id=item_id,entity_type='dish',dish_form=form,name=item_id),
                distance=distance,modality='image')


def test_image_gate_keeps_multiple_compatible_variants_not_just_top_one():
    rows=[row('first','pancake',.2),row('wrong-roll','roll',.21),
          row('second','pancake',.3),row('wrong-rice','rice',.4),row('unknown',None,.5)]
    kept,signal=filter_image_only_form(rows,Embedder(),Image.new('RGB',(4,4)))
    assert [r['id'] for r in kept]==['first','second']
    assert set(signal['removed_ids'])=={'wrong-roll','wrong-rice','unknown'}
    assert signal['calibrated_probability'] is False


def test_ambiguous_forms_ask_for_description_instead_of_guessing():
    with pytest.raises(ImageQueryClarification) as error:
        filter_image_only_form([row('a','pancake',.2)],Embedder(ambiguous=True),Image.new('RGB',(4,4)))
    assert error.value.details['reason']=='image_form_uncertain'
    message=format_workflow_result(dict(status='needs_clarification',clarification=str(error.value),image_diagnostics=error.value.details))
    assert 'mô tả' in message and 'ô xác nhận' not in message


def test_text_form_signal_disagreeing_with_gallery_does_not_hard_classify():
    with pytest.raises(ImageQueryClarification):
        filter_image_only_form([row('a','roll',.2),row('b','pancake',.3)],Embedder(),Image.new('RGB',(4,4)))


def test_one_prompt_disagreement_does_not_overturn_mean_and_gallery_agreement():
    class MixedPrompts:
        def embed_images(self,images):return [[1.,0.]]
        def embed_text(self,prompt):
            if prompt==FORM_PROMPTS['pancake'][0]:return [1.,0.]
            if prompt==FORM_PROMPTS['pancake'][1]:return [.6,.8]
            if prompt==FORM_PROMPTS['rice'][0]:return [0.,1.]
            if prompt==FORM_PROMPTS['rice'][1]:return [1.,0.]
            return [-1.,0.]
    rows,signal=filter_image_only_form([row('a','pancake',.2),row('b','rice',.3)],MixedPrompts(),Image.new('RGB',(4,4)))
    assert signal['prompt_bank_winners']==['pancake','rice']
    assert signal['agreement_votes']==2 and [r['id'] for r in rows]==['a']


def test_combined_query_does_not_inherit_image_only_form_filter():
    class Store:
        def has_collection(self,name):return True
        def search(self,*args,**kwargs):return [row('noodles','noodle_soup',.2),row('rice','rice',.3)]
        @property
        def image_embedder(self):raise AssertionError('image-only structural inference must not override combined text')
    rows=retrieve_candidates(Store(),'Món khác về hình thức',UserPreferences(),query_image=Image.new('RGB',(4,4)))
    assert {r['id'] for r in rows}=={'noodles','rice'}


def test_empty_hard_filtered_gallery_stays_empty_without_classification():
    kept,signal=filter_image_only_form([],object(),Image.new('RGB',(4,4)))
    assert kept==[] and signal['reason']=='no_image_candidates'
