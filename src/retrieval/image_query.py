"""Image payload decoding and explicit confirmation for identity-dependent rules.

Nearest gallery pictures are suggestions, not a calibrated dish classifier.
Never infer a hard exclusion from an unconfirmed nearest-neighbor identity.
"""
from pathlib import Path
import math
from weakref import WeakKeyDictionary


# Broad food structures already represented by dish_form metadata. These are
# not dish names, case IDs, approved labels, or learned dev-specific prompts.
FORM_PROMPTS = {
    'noodle_soup': ('A photo of noodle soup served in a bowl.',
                    'A photo of a dish of noodles in broth.'),
    'noodle_dish': ('A photo of dry noodles with meat and vegetables.',
                    'A photo of a noodle dish served on a plate.'),
    'roll': ('A photo of soft rice paper rolls served on a plate.',
             'A photo of small wrapped food rolls with filling.'),
    'pancake': ('A photo of a savory pancake or crepe served on a plate.',
                'A photo of a thin flat or folded pancake with filling.'),
    'rice': ('A photo of rice with meat and vegetables on a plate.',
             'A photo of a dish with a mound of rice and toppings.'),
    'sandwich': ('A photo of a bread sandwich with filling.',
                 'A photo of a filled bread loaf served as a sandwich.'),
}
MIN_FORM_SIMILARITY = 0.20
# Only reject numerical ties. A fixed cosine gap is not a calibrated confidence
# measure; agreement below is checked at the structural-selection step instead.
MIN_FORM_MARGIN = 1e-6
_FORM_VECTORS = WeakKeyDictionary()


def _unit(vector):
    length = math.sqrt(sum(float(x)**2 for x in vector))
    if not length or not math.isfinite(length):
        raise ValueError('Invalid image-form embedding.')
    return [float(x)/length for x in vector]


def image_form_signal(embedder, query_image):
    """Coarse, uncalibrated CLIP form signal; never an exact dish identity."""
    if embedder not in _FORM_VECTORS:
        forms = {}; banks = [{},{}]
        for form,prompts in FORM_PROMPTS.items():
            vectors = [_unit(embedder.embed_text(prompt)) for prompt in prompts]
            for i,vector in enumerate(vectors):banks[i][form] = vector
            forms[form] = _unit([sum(values)/len(vectors) for values in zip(*vectors)])
        _FORM_VECTORS[embedder] = dict(mean=forms,banks=banks)
    query = _unit(embedder.embed_images([load_query_image(query_image)])[0])
    prototypes = _FORM_VECTORS[embedder]
    if any(len(query)!=len(vector) for vector in prototypes['mean'].values()):
        raise ValueError('Image-form embedding dimensions differ.')
    scores = {form:sum(a*b for a,b in zip(query,vector))
              for form,vector in prototypes['mean'].items()}
    bank_scores = [{form:sum(a*b for a,b in zip(query,vector)) for form,vector in bank.items()}
                   for bank in prototypes['banks']]
    bank_winners = [max(bank,key=bank.get) for bank in bank_scores]
    ordered = sorted(scores,key=scores.get,reverse=True)
    best = ordered[0]; margin = scores[best]-scores[ordered[1]]
    return dict(form=best,scores=scores,margin=margin,prompt_bank_winners=bank_winners,
                accepted=scores[best]>=MIN_FORM_SIMILARITY and margin>=MIN_FORM_MARGIN,
                minimum_similarity=MIN_FORM_SIMILARITY,minimum_margin=MIN_FORM_MARGIN,
                calibrated_probability=False)


def filter_image_only_form(candidates, embedder, query_image):
    """Avoid padding image-only answers with incompatible food structures.

    Mean CLIP text-form evidence and the nearest gallery's metadata must agree.
    At least one prompt bank must also vote for that form (2/3 votes including
    the gallery), so a single descriptor need not overturn other evidence.
    Ambiguity triggers clarification rather than a guessed hard exclusion.
    Combined requests keep their explicit text-driven interpretation.
    """
    if not candidates:
        return [],dict(accepted=False,reason='no_image_candidates')
    signal = image_form_signal(embedder,query_image)
    nearest = min(candidates,key=lambda item:item['distance'])
    signal['nearest_gallery_form'] = (nearest.get('record') or {}).get('dish_form')
    votes = signal['prompt_bank_winners']+[signal['nearest_gallery_form']]
    signal['agreement_votes'] = votes.count(signal['form'])
    signal['accepted'] = signal['accepted'] and signal['form']==signal['nearest_gallery_form'] and signal['agreement_votes']>=2
    if not signal['accepted']:
        raise ImageQueryClarification('Chưa xác định rõ dạng món trong ảnh. Hãy thêm mô tả dạng món cùng ảnh để làm rõ.',
                                      dict(reason='image_form_uncertain',image_form=signal))
    kept = [item for item in candidates if (item.get('record') or {}).get('dish_form')==signal['form']]
    signal['removed_ids'] = [item['id'] for item in candidates if item not in kept]
    signal['retained_ids'] = [item['id'] for item in kept]
    return kept,signal


class ImageQueryClarification(ValueError):
    def __init__(self, message: str, details: dict):
        super().__init__(message)
        self.details = details


def load_query_image(value):
    from PIL import Image, ImageOps
    if isinstance(value, Image.Image):
        return ImageOps.exif_transpose(value).convert('RGB').copy()
    if not isinstance(value, (str, Path)):
        raise ValueError('Ảnh query phải là file ảnh local hoặc PIL image.')
    try:
        with Image.open(value) as image:
            return ImageOps.exif_transpose(image).convert('RGB').copy()
    except (OSError, ValueError) as exc:
        raise ValueError('Không đọc được file ảnh query.') from exc


def concept_options(store) -> dict[str, str]:
    if not store.has_collection('dish_image'):
        return {}
    rows = store.collections['dish_image'].get(include=['metadatas'])
    return {m['concept_id']:m.get('name_vi') or m.get('name') or m['concept_id']
            for m in rows['metadatas'] if m.get('concept_id')}
