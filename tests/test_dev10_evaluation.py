import math

import pytest

from evaluation.dev10.evaluate import grade, ranking_metrics


def case(main=(), hard=(), soft=(), input_type='text'):
    return dict(input_type=input_type, main=list(main), hard=list(hard), soft=list(soft))


def test_known_hard_violation_is_zero_even_with_other_required_evidence_missing():
    assert grade(case(hard=['roll', 'cold']), {'roll': False, 'cold': None})[0] == 0


def test_missing_required_temperature_is_u_not_zero():
    assert grade(case(main=['soup'], hard=['hot']), {'soup': True, 'hot': None})[0] == 'U'


def test_missing_soft_evidence_is_one_when_main_and_hard_are_satisfied():
    assert grade(case(main=['roll'], soft=['light_meal', 'cold']), {'roll': True})[0] == 1


def test_irrelevant_missing_metadata_does_not_prevent_two():
    assert grade(case(main=['roll']), {'roll': True, 'price': None})[0] == 2


def test_fully_supported_hard_and_soft_requirements_receive_two():
    assert grade(case(main=['roll'], hard=['cold'], soft=['light']), {'roll': True, 'cold': True, 'light': True})[0] == 2


def test_missing_query_image_blocks_annotation_instead_of_creating_u():
    with pytest.raises(ValueError, match='input blocker'):
        grade(case(input_type='combined'), {})


def test_u_and_verified_no_match_are_not_silently_scored_as_complete_ranking_qrels():
    assert ranking_metrics(['a'], {'a': 'U', 'b': 0}) is None
    assert ranking_metrics(['a'], {'a': 0, 'b': 0}) is None


def test_short_ranking_uses_fixed_precision_denominator_and_graded_ndcg():
    metrics = ranking_metrics(['c', 'a'], {'a': 2, 'b': 1, 'c': 0})
    assert metrics['precision_at_3'] == pytest.approx(1/3)
    assert metrics['recall_at_3'] == pytest.approx(1/2)
    assert metrics['mrr_at_3'] == pytest.approx(1/2)
    assert metrics['ndcg_at_3'] == pytest.approx((3/math.log2(3))/(3+1/math.log2(3)))
