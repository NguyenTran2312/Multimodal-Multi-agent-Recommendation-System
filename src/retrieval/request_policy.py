"""Bounded request safeguards; no benchmark IDs, food-name lists or inferred facts.

Evidence contract is scalar metadata, scoped to the returned record ID. Existing
catalog records lacking these assertions remain unknown; no index is rewritten.
"""
from __future__ import annotations

import math
import re
import unicodedata


def plain(text):
    text = unicodedata.normalize('NFC', text).casefold().replace('đ', 'd')
    return ' '.join(''.join(c for c in unicodedata.normalize('NFD', text)
                           if unicodedata.category(c) != 'Mn').split())


def vietnamese(query):
    return bool(re.search(r'\b(?:toi|mon|goi y|bua|nhan mon|don|giup)\b', plain(query)))


class RequestBlocked(ValueError):
    def __init__(self, status, reason, message, **details):
        super().__init__(message)
        self.status, self.reason, self.details = status, reason, details


def blocked_result(error):
    field = 'clarification' if error.status == 'needs_clarification' else 'evidence_message'
    return {'status': error.status, 'candidates': [], field: str(error),
            'policy_diagnostics': {'reason': error.reason, **error.details}, 'image_diagnostics': {}}


def ensure_query_context(query, query_image=None, preferences=None):
    text = plain(query)
    # Negated context references do not establish a dependency on previous state.
    active = re.sub(r'\b(?:do not|don\x27t|not|khong) (?:want|need|muon|can)\s+'
                    r'(?:(?:my|our) (?:previous|last) (?:meal )?order|mon (?:do|ay))\b', '', text)
    reason = None
    if query_image is None and re.search(
        r'\b(?:like|similar to|match.*?to|shown in|giong|nhu|theo|trong)\b.{0,55}\b(?:photo(?:graph)?|picture|image|anh)\b', active):
        reason = 'missing_image'
    elif re.search(r'\b(?:(?:my|our) (?:previous|last) (?:meal )?order|don (?:lan |hom )?truoc|bua.{0,20}lan truoc)\b', active):
        reason = 'missing_history'
    elif re.search(r'\b(?:that (?:one|dish|meal)|mon (?:do|ay))\b', active):
        reason = 'missing_referent'
    elif re.search(r'\b(?:near me|near my (?:current )?location|gan (?:toi|cho toi|cho o|vi tri (?:cua )?toi))\b', active):
        location = getattr(preferences, 'location', None)
        strict = getattr(preferences, 'strict_constraints', None)
        location = location or getattr(strict, 'location', None)
        # A remote "in ..." in a relative food description is not a location.
        # Accept a direct locative attached to the near-me reference only.
        supplied = re.search(r'\b(?:near me|near my (?:current )?location|gan (?:toi|cho toi|cho o|vi tri (?:cua )?toi))\s+'
            r'(?:in|at|tai|o)\s+(?!day\b|toi\b|gan\b|hien tai\b|the (?:moment|morning|evening|afternoon)\b|present\b)([a-z0-9][a-z0-9 ]+)', active)
        if not location and not supplied:
            reason = 'missing_location'
    if reason:
        messages = {
            'missing_image': ('Bạn vui lòng đính kèm ảnh món ăn cần đối chiếu.', 'Please attach the food image you want me to match.'),
            'missing_history': ('Bạn muốn đặt lại món nào? Hãy cho biết đơn trước; tôi chưa có lịch sử đơn hàng của bạn.', 'Which meal should I repeat? Please describe your previous order; I do not have your order history.'),
            'missing_referent': ('Bạn đang nói đến món nào? Hãy cho biết tên hoặc mô tả món đó.', 'Which dish are you referring to? Please give its name or description.'),
            'missing_location': ('Bạn đang ở khu vực hoặc địa chỉ nào để tìm món gần đó? Chỉ có thể so giá khi có giá đã xác minh.', 'What area or address should I search near? Price comparisons also require verified prices.'),
        }
        raise RequestBlocked('needs_clarification', reason, messages[reason][0 if vietnamese(query) else 1])


def exact_only_target(query):
    text = plain(query)
    if not re.search(r'\b(?:no (?:\w+ )?(?:substitutes?|alternatives?|replacements?)|do not (?:offer )?(?:substitutes?|replace)|khong (?:thay(?: bang| the)?|doi)(?: mon khac)?)\b', text):
        return None
    original = unicodedata.normalize('NFC', query).casefold()
    match = re.search(r'\b(?:(?:i\s+)?only\s+(?:(?:want|eat|accept|take)\s+)?|(?:(?:tôi|toi)\s+)?(?:chỉ|chi)\s+(?:(?:muốn|muon|ăn|an|lấy|lay)\s+)?)(.+?)(?:[;.!?]|$)', original)
    if not match:
        return None
    target = re.sub(r',?\s*(?:please|nhé|nhe)\s*$', '', match.group(1)).strip(' \"\'“”')
    if re.search(r'\b(?:or|either|hoac|hay)\b', plain(target)):
        return None
    target = re.sub(r'^(?:a|an|the)\s+', '', target)
    if re.match(r'^(?:restaurant|recipe|quan|nha hang|cong thuc)\b', plain(target)):
        return None
    return target or None


ALLERGENS = {'soy': ('soy', 'soya', 'dau nanh'), 'peanut': ('peanut', 'peanuts', 'dau phong', 'lac'),
             'almond': ('almond', 'almonds', 'hanh nhan'), 'sesame': ('sesame', 'me', 'vung'),
             'milk': ('milk', 'sua'), 'egg': ('egg', 'eggs', 'trung'), 'shellfish': ('shellfish', 'hai san co vo')}


def guard_evidence_basis(clause, query):
    unsupported = re.search(
        r'(?:\b(?:per|moi|tren)\s*|/)\s*(?:\d+\s*)?'
        r'(?:g|grams?|kg|kilograms?|package|pack|box|bottle|bag|hop|chai)\b', clause)
    if unsupported:
        message = ('Chưa có thông tin đã xác minh theo đơn vị này; không tự quy đổi giữa mỗi phần và khối lượng hoặc bao gói.'
                   if vietnamese(query) else 'I cannot verify this basis or convert between per-serving and weight/package values without verified portion information.')
        raise RequestBlocked('insufficient_evidence', 'unsupported_evidence_basis', message)


def evidence_preferences(query, strict):
    """Parse bounded numeric/verified requirements; soft or negated clauses stay soft."""
    strict = dict(strict)
    clauses = re.split(r'[;\n]|(?<!\d),|,(?!\d)|\b(?:but|nhung)\b|'
        r'\b(?:and|va)\b(?=\s+(?:(?:it|this|i)\s+)?(?:must|only|require|need|prefer|bat buoc|chi|uu tien)\b)', plain(query))
    for clause in clauses:
        if re.search(r'\b(?:prefer(?:ably)?|uu tien|if possible|neu co|(?:do not|don\x27t) (?:require|need)|not (?:required|(?:a|an)\b)|khong (?:can|bat buoc)|no .{0,25}required)\b', clause):
            continue
        if 'protein' in clause:
            match = re.search(r'(?:at least|minimum(?: of)?|>=|toi thieu|it nhat)\s*(\d+(?:[.,]\d+)?)\s*(?:g|grams?)\b', clause)
            if match:
                guard_evidence_basis(clause, query)
                value = float(match.group(1).replace(',', '.'))
                strict['min_protein_g_per_serving'] = max(value, strict.get('min_protein_g_per_serving') or 0)
        match = re.search(r'\b(under|below|no more than|at most|up to|maximum(?: of)?|duoi|toi da|khong qua)\s*(\d[\d.,]*)\s*(?:vnd|dong|d)\b', clause)
        if match:
            guard_evidence_basis(clause, query)
            value = float(re.sub(r'[.,](?=\d{3}(?:\D|$))', '', match.group(2)).replace(',', '.'))
            old = strict.get('max_price_vnd_per_serving')
            if old is None or value <= old:
                strict['max_price_vnd_per_serving'] = value
                strict['price_limit_inclusive'] = match.group(1) not in {'under', 'below', 'duoi'}
        elif (re.search(r'\b(?:under|below|no more than|at most|up to|duoi|toi da|khong qua)\s*[$€£]?\s*\d', clause)
              and re.search(r'\b(?:usd|eur|vnd|dollars?|dong)\b|[$€£₫]', clause)):
            message = ('Chưa đủ thông tin giá đã xác minh theo tiền tệ hoặc đơn vị yêu cầu; tôi không tự quy đổi giá.'
                       if vietnamese(query) else 'I do not have verified prices in the requested currency or basis; I cannot silently convert prices.')
            raise RequestBlocked('insufficient_evidence', 'unsupported_evidence_basis', message)
        for allergen, aliases in ALLERGENS.items():
            choices = '|'.join(re.escape(a) for a in aliases)
            if (re.search(r'\b(?:' + choices + r')[ -]free\b', clause) or
                re.search(r'\b(?:khong chua|without|allergic to|di ung)\s+(?:' + choices + r')\b', clause)):
                values = strict.get('allergen_free') or []
                if allergen not in values:
                    strict['allergen_free'] = [*values, allergen]
        if re.search(r'\b(?:pickup address|dia chi nhan mon)\b', clause):
            strict['verified_pickup_address'] = True
            location = re.search(r'\b(?:pickup address|dia chi nhan mon)\b.{0,25}?\b(?:in|at|tai|o)\s+(.+?)(?:[.!?]|$)', clause)
            if location and strict.get('pickup_location') is None:
                strict['pickup_location'] = location.group(1).strip()
    if strict.get('requested_dish') is None:
        strict['requested_dish'] = exact_only_target(query)
    return strict


def evidence_requirements(strict):
    return [key for key in ('min_protein_g_per_serving', 'max_price_vnd_per_serving', 'allergen_free', 'verified_pickup_address')
            if strict.get(key) is not None and strict.get(key) != [] and strict.get(key) is not False]


def _verified(record, kind, item_id):
    source = record.get(kind + '_evidence_source')
    return (record.get(kind + '_verified') is True and isinstance(source, str)
            and source.startswith(('https://', 'http://'))
            and record.get('id', item_id) == item_id
            and record.get(kind + '_evidence_record_id') == item_id)


def _number(value):
    return isinstance(value, (float, int)) and not isinstance(value, bool) and math.isfinite(value) and value >= 0


def _location(value):
    return re.sub(r'\bquan\s+(\d+)\b', r'district \1', plain(value))


def evidence_status(record, item_id, key, strict):
    if key == 'min_protein_g_per_serving':
        value = record.get('protein_g_per_serving')
        if not _verified(record, 'protein', item_id) or record.get('protein_unit') != 'g/serving' or not _number(value):
            return None
        return value >= strict[key]
    if key == 'max_price_vnd_per_serving':
        value = record.get('price_vnd_per_serving')
        if (not _verified(record, 'price', item_id) or record.get('price_currency') != 'VND'
                or record.get('price_basis') != 'serving' or not _number(value)):
            return None
        return value <= strict[key] if strict.get('price_limit_inclusive', True) else value < strict[key]
    if key == 'allergen_free':
        ingredients = record.get('ingredients') or []
        if isinstance(ingredients, str):
            ingredients = [ingredients]
        if isinstance(ingredients, list) and any(
            re.search(r'\b' + re.escape(alias) + r'\b(?![ -]free\b)', plain(ingredient))
            for a in strict[key] for alias in ALLERGENS.get(a, (a,))
            for ingredient in ingredients if isinstance(ingredient, str)):
            return False
        if not _verified(record, 'allergen', item_id) or record.get('ingredients_complete') is not True:
            return None
        values = [record.get(a + '_free_verified') for a in strict[key]]
        if any(v is False for v in values):
            return False
        return True if all(v is True for v in values) else None
    if key == 'verified_pickup_address':
        address = record.get('pickup_address')
        if not _verified(record, 'pickup', item_id) or not isinstance(address, str) or not address.strip():
            return None
        wanted, actual = strict.get('pickup_location'), record.get('pickup_location')
        if wanted and (not isinstance(actual, str) or not actual.strip()):
            return None
        return not wanted or _location(wanted) == _location(actual)
    raise ValueError(key)


def filter_evidence_candidates(candidates, strict, query):
    required = evidence_requirements(strict)
    if not required:
        return candidates
    accepted, unknown = [], not candidates
    for candidate in candidates:
        statuses = [evidence_status(candidate.get('record') or {}, str(candidate['id']), key, strict) for key in required]
        if all(s is True for s in statuses):
            accepted.append(candidate)
        # A known conflict is sufficient to reject, even if a different attribute is unknown.
        elif False not in statuses:
            unknown = True
    if not accepted and unknown:
        labels = {'min_protein_g_per_serving': ('protein mỗi phần', 'protein per serving'),
                  'max_price_vnd_per_serving': ('giá mỗi phần', 'price per serving'),
                  'allergen_free': ('thành phần đầy đủ và xác nhận không chứa chất gây dị ứng', 'complete allergen declaration'),
                  'verified_pickup_address': ('địa chỉ nhận món', 'pickup address')}
        fields = '; '.join(labels[k][0 if vietnamese(query) else 1] for k in required)
        message = (f'Chưa đủ thông tin đã xác minh về {fields} cho món phù hợp. Tôi chưa thể xác nhận yêu cầu này.'
                   if vietnamese(query) else f'I do not have sufficient verified information about {fields} for a suitable item. I cannot confirm this requirement.')
        raise RequestBlocked('insufficient_evidence', 'missing_required_evidence', message, required=required)
    return accepted
