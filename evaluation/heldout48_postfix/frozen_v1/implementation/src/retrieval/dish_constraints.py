"""Literal dish requirements inside the existing preference/filter path.

This is a bounded fallback for explicit VI/EN phrases, not a general NLU model.
No query IDs, food names, evaluation labels or expected rankings are embedded.
"""
from __future__ import annotations

import re
import unicodedata

from src.agents.schemas import UserPreferences
from src.retrieval.dietary import normalize_dietary


def _plain(value: str) -> str:
    value = unicodedata.normalize('NFC', value).casefold()
    value = ''.join(c for c in unicodedata.normalize('NFD', value) if unicodedata.category(c) != 'Mn')
    return re.sub(r'\s+', ' ', value.replace('đ', 'd')).strip()


def _affirmative(text: str, pattern: str) -> bool:
    for match in re.finditer(pattern, text):
        before = text[max(0, match.start()-45):match.start()]
        if not re.search(r'(?:khong(?: muon| an| phai| can| bat buoc| de xuat| goi y)?|tranh|avoid|without|not(?: want| require)?)(?: (?:mot|bat ky|a|any))?\s*$', before):
            return True
    return False


def _dietary_requests(query: str):
    # Keep Vietnamese accents when matching diets: "cháy" is not "chay".
    text = unicodedata.normalize('NFC', query).casefold()
    # A comma before "or" does not end the alternative dietary expression.
    text = re.sub(r'[,;]\s*(?=(?:or|hoặc|hoac|hay)\b)', ' ', text)
    pattern = (r'\b(?:thuần\s+chay|thuan\s+chay|vegan|vegetarian|(?:ăn|an)\s+chay|chay|'
               r'gluten[\s-]+free|(?:không|khong)(?:\s+(?:được|duoc))?'
               r'(?:\s+(?:chứa|chua|có|co))?\s+gluten|'
               r'(?:without|not\s+(?:contain|include))\s+gluten)\b')
    clauses = re.split(r'[,;.!?\n]|\b(?:nhưng|nhung|but)\b|'
                       r'\b(?:that|which)\s+(?=(?:must|only)\b)', text)
    for clause in clauses:
        # An alternative is not a conjunction of mandatory restrictions.
        if re.search(r'\b(?:hay(?!\s+nhat\b)|hoac|either|or)\b', _plain(clause)):
            continue
        for match in re.finditer(pattern, clause):
            before = _plain(clause[:match.start()])
            if re.search(
                r'\b(?:khong|not|no need|non|avoid|tranh)[\s-]*'
                r'(?:(?:bat buoc|nhat thiet|can|muon|an|phai|de xuat|goi y|want|need|require|'
                r'strictly|necessarily|to|eat|for|a|any|mon|food|dish)\s*)*$', before
            ):
                continue
            term = _plain(match.group())
            requirement = ('gluten-free' if 'gluten' in term else
                           'vegan' if term in {'vegan', 'thuan chay'} else 'vegetarian')
            # Preserve accents here too: the pronoun "chị" is not "chỉ" (only).
            markers = re.findall(r'\b(?:bắt buộc|bat buoc|must|only|chỉ|chi|ưu tiên|uu tien|'
                                 r'prefer(?:ably)?|optional|open to)\b', clause[:match.start()])
            mandatory = bool(markers and _plain(markers[-1]) in {'bat buoc', 'must', 'only', 'chi'})
            after = _plain(clause[match.end():])
            mandatory = mandatory or bool(re.match(
                r'^(?:(?:la|is|are|options?|food|dishes|meals)\s+)*'
                r'(?:bat buoc|required|mandatory|only)\b', after))
            if re.match(r'^(?:if available|if possible|neu co(?: the)?)\b', after):
                mandatory = False
            yield requirement, mandatory


def resolve_dish_preferences(query: str, preferences: UserPreferences) -> UserPreferences:
    from src.retrieval.request_policy import evidence_preferences
    data = preferences.model_dump()
    strict = evidence_preferences(query, data['strict_constraints'])
    for requirement, mandatory in _dietary_requests(query):
        if requirement not in {normalize_dietary(term) for term in data['dietary_preferences']}:
            data['dietary_preferences'].append(requirement)
        if mandatory:
            restrictions = strict.get('dietary_preferences') or []
            if requirement not in {normalize_dietary(term) for term in restrictions}:
                strict['dietary_preferences'] = [*restrictions, requirement]
    text = _plain(query)
    parts = re.split(r'\b(?:uu tien|prefer(?:ably)?)\b', text, maxsplit=1)
    main, soft = parts[0], parts[1] if len(parts)>1 else ''

    def require(key, value):
        if strict.get(key) is None:
            strict[key] = value

    def prefer(key, value):
        if data.get(key) is None:
            data[key] = value

    roll = _affirmative(main, r'\b(?:mon (?:dang )?cuon|rolled (?:dish|food)|rice paper rolls)\b')
    soup = _affirmative(main, r'\b(?:mon nuoc|noodle soup|soup dish)\b')
    alternative = bool(re.search(r'\b(?:hay|hoac|either|or)\b', main))
    if roll and not alternative:
        require('dish_form', 'roll')
    if soup and not alternative:
        require('dish_form', 'soup')
    if not alternative and _affirmative(main, r'\b(?:mon dang soi|noodle dish)\b'):
        require('dish_form', 'noodle')
    if _affirmative(main, r'\b(?:mon khac mon trong anh|different (?:dish|food) (?:from|than) (?:the )?(?:photo|image))\b'):
        require('different_from_image', True)
    if not alternative and _affirmative(main, r'\b(?:mon nuoc nong|phuc vu nong|an nong|served hot)\b'):
        require('serving_temperature', 'hot')
    if not alternative and _affirmative(main, r'\b(?:an nguoi|phuc vu nguoi|served cold)\b'):
        require('serving_temperature', 'cold')
    if _affirmative(soft, r'\b(?:an nguoi|phuc vu nguoi|cold|room temperature)\b'):
        prefer('serving_temperature', 'cold')
    if _affirmative(soft, r'\b(?:dang cuon|rolls?)\b'):
        prefer('dish_form', 'roll')
    if _affirmative(soft, r'\b(?:mon nuoc|noodle soup)\b'):
        prefer('dish_form', 'soup')
    if _affirmative(text, r'\b(?:bua (?:an )?nhe|light meal)\b'):
        prefer('light_meal_fit', True)
    if _affirmative(soft, r'\bvi thanh\b'):
        prefer('delicate_flavor', True)
    if not alternative and _affirmative(main, r'\b(?:bat buoc|must)\b') and _affirmative(main, r'\b(?:it cay|low spice|mild)\b'):
        require('low_spice_confirmed', True)

    if re.search(r'(?:khong thay bang mon khac|khong thay the|no substitutes?|no alternatives?)', text):
        original = unicodedata.normalize('NFC', query).casefold()
        match = re.search(r'(?:tôi\s+)?chỉ\s+muốn\s+(.+?)(?:;|[.!?]|$)', original)
        if match is None:
            match = re.search(r'(?:toi\s+)?chi\s+muon\s+(.+?)(?:;|[.!?]|$)|(?:i\s+)?only\s+want\s+(.+?)(?:;|[.!?]|$)', original)
        if match:
            target = next(value for value in match.groups() if value is not None).strip(' \"\'“”')
            if target:
                require('requested_dish', target)
    data['strict_constraints'] = strict
    return UserPreferences.model_validate(data)


def attribute_status(record: dict, attribute: str, wanted) -> bool | None:
    if attribute == 'dish_form':
        if wanted == 'noodle':
            value = record.get('dish_form')
            return value in {'noodle_soup','noodle_dish'} if value else None
        if wanted == 'soup':
            value = record.get('is_soup')
            return value if isinstance(value, bool) else None
        value = record.get('dish_form')
        return value == wanted if value else None
    if attribute == 'serving_temperature':
        actual = record.get('serving_temperature')
        if not actual:
            return None
        return actual in {'cold', 'room_temperature'} if wanted == 'cold' else actual == wanted
    value = record.get(attribute)
    return value == wanted if isinstance(value, bool) else None


def filter_dish_attributes(candidates: list[dict], strict: dict) -> list[dict]:
    attributes = {key:value for key,value in strict.items()
                  if key in {'dish_form','serving_temperature','low_spice_confirmed'} and value is not None}
    return [candidate for candidate in candidates if all(
        attribute_status(candidate.get('record') or {}, key, value) is True for key,value in attributes.items())]
