from __future__ import annotations

import os
import unicodedata

from pydantic import BaseModel, Field

from src.agents._common import invoke_structured
from src.agents.nutrition import analyze_nutrition
from src.agents.profile import build_profile
from src.agents.prompt_policy import compose_prompt
from src.agents.recommender import generate_recommendations
from src.agents.schemas import UserPreferences
from src.agents.style import analyze_style
from src.agents.trends import analyze_trends
from src.config import Settings
from src.data.vietnamese import FOODLENS_SOURCE, STREETFOOD_SOURCE
from src.retrieval.external import (
    deduplicate_candidates,
    restaurant_evidence_to_candidate,
    should_use_external_search,
    web_result_to_evidence,
)
from src.retrieval.fusion import fuse_rank
from src.retrieval.dietary import filter_dietary_candidates
from src.retrieval.dish_constraints import resolve_dish_preferences, filter_dish_attributes
from src.retrieval.image_query import ImageQueryClarification, concept_options, filter_image_only_form
from src.retrieval.ranking import rerank_candidates, _named_dish_matches
from src.retrieval.search import filter_location_budget_candidates
from src.retrieval.vector_store import VectorStore
from src.retrieval.request_policy import (ensure_query_context, exact_only_target,
    evidence_requirements, filter_evidence_candidates)
from src.tools.web_search import RestaurantWebEvidence, TavilyWebSearchClient
from src.workflow.recommendation import (
    CompiledGraphWorkflow,
    RecommendationWorkflow,
    WorkflowError,
    build_recommendation_graph,
)


PREFERENCE_PROMPT = compose_prompt(
    """
TASK: Extract only explicit culinary preferences into the UserPreferences schema.

For dish requests, record an explicitly requested main form (roll/soup) and required
serving temperature in strict_constraints. Put optional temperature, light-meal fit,
delicate flavor or form preferences in their soft fields. 'Cold' includes room temperature
for this pilot. Set requested_dish only for an explicit exact-only request with no
substitutes; preserve the requested name even if it may be absent from the catalog.
Never infer temperature or low-spice confirmation from a dish name.
For 'different dish from the image', set different_from_image=true, but never guess
the image identity. A noodle dish form includes noodle soups and dry noodle dishes.

Preserve explicit per-serving protein minimums and VND price maximums as
min_protein_g_per_serving and max_price_vnd_per_serving in strict_constraints.
For a strict "under" price limit set price_limit_inclusive=false. Record explicit
allergen exclusions in allergen_free, and verified pickup-address requests with
verified_pickup_address and pickup_location. Extract requests, never fabricate
evidence or convert units, currencies, portion weights or ingredient omissions.

Interpret English and Vietnamese culinary wording, including established cuisine and dish
names. Preserve cuisine, budget, atmosphere, dietary preference, and location intent when
stated. Optional wording such as "prefer" or "ưu tiên" denotes soft preferences.
The defining form/temperature of the requested dish is a main need, as described above.
For other attributes, "would like" or "muốn" alone does not make a preference mandatory.
Put other values in strict_constraints only when the user clearly makes them mandatory
with "must", "only", "exactly", a hard upper/lower limit, "chỉ", "bắt buộc", or an
equivalent unambiguous requirement.

Do not infer an unstated location, budget, allergy, dietary status, cuisine, atmosphere, or
other constraint. Normalize obvious synonyms only when their meaning is unambiguous. Use
empty lists or null for fields the user did not specify. Do not turn a soft preference into
a hard filter.
"""
)

WEB_RESTAURANT_PROMPT = compose_prompt(
    """
TASK: Convert Tavily web-search results into grounded restaurant evidence.

Return a restaurant only when the supplied title, snippet, or URL gives enough evidence
that a specific restaurant is being described. Extract only fields explicitly supported by
the supplied result. Never infer cuisine, location, price, rating, menu, or opening hours
from the restaurant name alone. Preserve the exact source URL. If a field is unsupported,
leave it null or empty. Omit generic articles, list pages, and results that do not identify
a specific restaurant.
"""
)


class RestaurantWebEvidenceBatch(BaseModel):
    restaurants: list[RestaurantWebEvidence] = Field(default_factory=list)


def classify_intent(query: str) -> str:
    lowered = unicodedata.normalize("NFC", query).casefold()
    recipe_terms = ("recipe", "cook", "make at home", "ingredients", "công thức", "nấu")
    restaurant_terms = (
        "restaurant", "restaurants", "quán", "nhà hàng", "dinner", "open now",
        "nearby", "địa chỉ", "district", "compare two", "restaurant option",
    )
    dish_terms = (
        "dish", "meal", "food", "món", "something similar", "alternative",
        "noodles", "noodle", "bún", "phở", "pho", "bánh", "cơm", "rice",
    )
    if any(token in lowered for token in recipe_terms):
        return "recipe"
    if exact_only_target(query):
        return "dish"
    if any(token in lowered for token in restaurant_terms):
        return "restaurant"
    if any(token in lowered for token in dish_terms):
        return "dish"
    return "restaurant"


def extract_preferences(query: str, llm) -> UserPreferences:
    preferences = invoke_structured(llm, UserPreferences, PREFERENCE_PROMPT, {"query": query})
    return resolve_dish_preferences(query, preferences)


def extract_restaurant_web_candidates(results, query: str, llm) -> list[RestaurantWebEvidence]:
    payload = {
        "query": query,
        "results": [item.model_dump() for item in results],
    }
    return invoke_structured(
        llm,
        RestaurantWebEvidenceBatch,
        WEB_RESTAURANT_PROMPT,
        payload,
    ).restaurants


def _strict_dict(preferences: UserPreferences) -> dict:
    strict = preferences.strict_constraints
    if hasattr(strict, "model_dump"):
        return strict.model_dump(exclude_none=True)
    return dict(strict or {})


def _enrich_vietnamese_dish(candidate: dict) -> dict:
    record = dict(candidate.get("record") or {})
    if not record.get("cuisine") and record.get("source_dataset") in {FOODLENS_SOURCE, STREETFOOD_SOURCE}:
        record["cuisine"] = "Vietnamese"
    candidate = dict(candidate)
    candidate["record"] = record
    return candidate


def _explicit_cuisine_conflict(candidate: dict, preferences: UserPreferences) -> bool:
    wanted = {str(value).casefold() for value in preferences.cuisine if value}
    if not wanted:
        return False
    actual = candidate.get("record", {}).get("cuisine")
    if not actual:
        return False
    actual_values = actual if isinstance(actual, list) else [actual]
    return not any(str(value).casefold() in wanted for value in actual_values)


def retrieve_candidates(
    store,
    query: str,
    preferences: UserPreferences,
    *,
    candidate_depth: int = 20,
    retrieval_k: int = 3,
    web_search_client=None,
    web_candidate_extractor=None,
    query_image=None,
    confirmed_image_concept: str | None = None,
    image_diagnostics: dict | None = None,
) -> list[dict]:
    query = query or ''
    ensure_query_context(query, query_image, preferences)
    if query_image is None and confirmed_image_concept is not None:
        raise ValueError('Cần ảnh query để xác nhận concept trong ảnh.')
    intent = 'dish' if query_image is not None else classify_intent(query)
    preferences = resolve_dish_preferences(query, preferences)
    kind = {"recipe": "recipes", "dish": "dish", "restaurant": "restaurants"}[intent]
    all_preferences = preferences.model_dump(exclude_none=True)
    soft_prefs = {
        key: value
        for key, value in all_preferences.items()
        if key in {"cuisine", "budget", "price", "location", "atmosphere", "dietary_preferences", "dish_form", "serving_temperature", "light_meal_fit", "delicate_flavor"} and value is not None and value != [] and value != ""
    }
    strict = _strict_dict(preferences)
    details = image_diagnostics if image_diagnostics is not None else {}
    if strict.get('different_from_image'):
        if query_image is None:
            raise ImageQueryClarification('Cần ảnh và xác nhận món trong ảnh trước khi loại món đó.',
                                          {'reason':'missing_query_image'})
        options = concept_options(store)
        if confirmed_image_concept is None:
            suggestions = store.search('dish', query, {}, k=candidate_depth,
                                       modality='image', query_image=query_image)
            seen = set(); choices = []
            for item in suggestions:
                record = item.get('record') or {}; cid = record.get('concept_id')
                if cid and cid not in seen:
                    seen.add(cid)
                    choices.append({'concept_id':cid,'name':options.get(cid,cid),'distance':item['distance']})
            details.update(reason='image_identity_confirmation_required',
                           suggestions=choices[:3], identity_confirmed=False)
            raise ImageQueryClarification('Hãy xác nhận món trong ảnh để tôi loại đúng món; ảnh gần nhất chưa đủ để kết luận identity.',details)
        if confirmed_image_concept not in options:
            raise ValueError('Concept xác nhận không có trong gallery; cần làm rõ món trong ảnh.')
        strict['excluded_concept_id'] = confirmed_image_concept
        details.update(identity_confirmed=True,excluded_concept_id=confirmed_image_concept,
                       identity_source='explicit_input_confirmation')

    dish_terms: list[str] = []
    if intent == "restaurant" and store.has_collection("dish_text"):
        for item in store.search("dish", query, {}, k=min(candidate_depth, 5), modality="text"):
            record = item.get("record") or {}
            term = record.get("name_vi") or record.get("name")
            if term:
                dish_terms.append(str(term))
            elif item.get("document"):
                dish_terms.append(str(item["document"]).split("|")[0].strip())

    search_preferences = {"strict_constraints": strict} if strict else {}
    text_results = store.search(
        kind,
        query,
        search_preferences,
        k=candidate_depth,
        modality="text",
        strict_only=bool(strict),
    ) if query.strip() else []
    image_kwargs = {'query_image':query_image} if query_image is not None else {}
    image_results = store.search(
        kind,
        query,
        search_preferences,
        k=candidate_depth,
        modality="image",
        strict_only=bool(strict),
        **image_kwargs,
    )

    if query_image is not None:
        # Visual fit must be supported by the same photographed variant.
        # A text-only recipe profile cannot borrow a different image's evidence.
        eligible_image_ids = {str(item['id']) for item in image_results}
        text_results = [item for item in text_results if str(item['id']) in eligible_image_ids]
        details.update(input_type='combined' if query.strip() else 'image',
                       visual_evidence_scope='same_image_record',
                       image_candidates=len(image_results),
                       reason=None if image_results else 'no_image_record_with_required_evidence')
    if intent == "dish":
        text_results = [_enrich_vietnamese_dish(item) for item in text_results]
        image_results = [_enrich_vietnamese_dish(item) for item in image_results]

    if query_image is not None and not query.strip():
        image_results,details['image_form'] = filter_image_only_form(image_results,store.image_embedder,query_image)

    fused = fuse_rank(text_results, image_results)
    fused = filter_evidence_candidates(fused, strict, query)
    fused = filter_dietary_candidates(fused, preferences.dietary_preferences,
                                      strict.get("dietary_preferences") or [])
    fused = filter_dish_attributes(fused, strict)
    if strict.get('excluded_concept_id'):
        fused = [item for item in fused if item.get('record',{}).get('concept_id')
                 and item['record']['concept_id']!=strict['excluded_concept_id']]
    if strict.get('requested_dish'):
        matching = _named_dish_matches(fused, strict['requested_dish'])
        fused = [candidate for candidate in fused if str(candidate['id']) in matching]
    ranked = rerank_candidates(fused, soft_prefs, dish_terms=dish_terms,
                               query=query if intent == "dish" else None)

    if intent == "restaurant" and preferences.cuisine:
        ranked = [item for item in ranked if not _explicit_cuisine_conflict(item, preferences)]

    exact = [item for item in ranked if item.get("match_type") == "exact"]
    selected = deduplicate_candidates(exact if exact else ranked)[: min(retrieval_k, 3)]

    # An exact-only request may not fall back to unrelated external candidates.
    if query_image is not None or strict.get('requested_dish') or evidence_requirements(strict):
        return selected

    if web_search_client is None or not should_use_external_search(query, selected, preferences):
        return selected

    try:
        web_results = web_search_client.search(query, max_results=5)
    except Exception:
        return selected

    evidence = [web_result_to_evidence(item).model_dump() for item in web_results]
    external_candidates: list[dict] = []
    if intent == "restaurant" and web_candidate_extractor is not None:
        try:
            extracted = web_candidate_extractor(web_results, query)
        except Exception:
            extracted = []
        for item in extracted:
            candidate = restaurant_evidence_to_candidate(item, soft_prefs)
            if candidate is not None and not _explicit_cuisine_conflict(candidate, preferences):
                external_candidates.append(candidate)

    merged = external_candidates + selected
    merged = filter_location_budget_candidates(merged, strict)
    merged = filter_dietary_candidates(merged, preferences.dietary_preferences,
                                       strict.get("dietary_preferences") or [])
    merged = filter_dish_attributes(merged, strict)
    merged = deduplicate_candidates(merged)
    merged.sort(
        key=lambda item: (
            item.get("match_type") != "exact",
            -float(item.get("ranking_score", 0.0)),
        )
    )
    merged = merged[: min(retrieval_k, 3)]
    if evidence:
        for candidate in merged:
            candidate.setdefault("external_evidence", evidence)
    return merged


def build_runtime(*, retrieval_only: bool = False) -> CompiledGraphWorkflow:
    if retrieval_only:
        # Use the same graph, stopping after its existing retrieval node.
        # No credentials, web provider or conversational model is constructed.
        settings = Settings(api_key='unused-local-retrieval')
        store = VectorStore.open(settings.chroma_path)

        def disabled(*args, **kwargs):
            raise RuntimeError('Conversational agents are disabled in retrieval-only mode.')

        workflow = RecommendationWorkflow(
            preference_extractor=lambda q: resolve_dish_preferences(q, UserPreferences()),
            retrieve=lambda q,p,**kwargs: retrieve_candidates(store,q,p,
                candidate_depth=settings.candidate_depth,retrieval_k=settings.retrieval_k,**kwargs),
            profile_agent=disabled,trend_agent=disabled,style_agent=disabled,
            nutrition_agent=disabled,recommender=disabled)
        return CompiledGraphWorkflow(build_recommendation_graph(workflow),retrieval_only=True,
                                     image_concepts=concept_options(store))
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        pass
    settings = Settings.from_env()
    store = VectorStore.open(settings.chroma_path)
    try:
        from langchain_openai import ChatOpenAI
    except ImportError as exc:
        raise RuntimeError(
            "langchain-openai is required. Install dependencies with `pip install -r requirements.txt`."
        ) from exc

    llm = ChatOpenAI(
        api_key=settings.api_key,
        model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
        temperature=0,
    )
    web_search_client = (
        TavilyWebSearchClient(settings.tavily_api_key)
        if settings.enable_web_search and settings.tavily_api_key
        else None
    )

    def retrieve(query: str, preferences: UserPreferences, **image_kwargs) -> list[dict]:
        return retrieve_candidates(
            store,
            query,
            preferences,
            candidate_depth=settings.candidate_depth,
            retrieval_k=settings.retrieval_k,
            web_search_client=web_search_client,
            web_candidate_extractor=(
                (lambda results, q: extract_restaurant_web_candidates(results, q, llm))
                if web_search_client is not None
                else None
            ),
            **image_kwargs,
        )

    workflow = RecommendationWorkflow(
        preference_extractor=lambda query: extract_preferences(query, llm),
        retrieve=retrieve,
        profile_agent=lambda preferences: build_profile(preferences, llm),
        trend_agent=lambda candidates, preferences: analyze_trends(candidates, preferences, llm),
        style_agent=lambda candidates, preferences: analyze_style(candidates, preferences, llm),
        nutrition_agent=lambda candidates, preferences: analyze_nutrition(candidates, preferences, llm),
        recommender=lambda candidates, analyses, preferences: generate_recommendations(
            candidates, analyses, preferences, llm
        ),
    )
    return CompiledGraphWorkflow(build_recommendation_graph(workflow),image_concepts=concept_options(store))


def format_workflow_result(result: dict) -> str:
    if result.get('status') == 'insufficient_evidence':
        return result['evidence_message']
    if result.get('status')=='needs_clarification':
        if result.get('policy_diagnostics'):
            return result['clarification']
        if result.get('image_diagnostics',{}).get('reason')=='image_form_uncertain':
            return result['clarification']
        names = [row['name'] for row in result.get('image_diagnostics',{}).get('suggestions',[])]
        return result['clarification'] + (' Gợi ý để đối chiếu: '+', '.join(names)+'.' if names else '') + ' Đính kèm lại ảnh, chọn món trong ô xác nhận rồi gửi lại.'
    if result.get('status')=='no_match' and result.get('image_diagnostics',{}).get('reason')=='no_image_record_with_required_evidence':
        return 'Chưa có phiên bản món có ảnh và đủ evidence cho các điều kiện bắt buộc. Không thể xác nhận chỉ từ ảnh hoặc ghép evidence của phiên bản khác.'
    if result.get('status')=='retrieval_only':
        lines = ['Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.']
        for i,item in enumerate(result.get('candidates',[]),1):
            record = item.get('record') or {}
            name = record.get('name_vi') or record.get('name') or item['id']
            note = ' — ưu tiên chưa xác minh/không đáp ứng: '+', '.join(item['preference_mismatches']) if item.get('preference_mismatches') else ''
            source = f" [Nguồn]({record['source_url']})" if record.get('source_url') else ''
            lines.append(f'{i}. **{name}**{note}{source}')
        return '\n\n'.join(lines)
    if result.get("status") == "no_match":
        preferences = result.get("preferences")
        strict = _strict_dict(preferences) if isinstance(preferences, UserPreferences) else {}
        if strict:
            return "I couldn't find a relevant candidate in the indexed data or current web evidence that satisfies the mandatory constraints in your request."
        return "I couldn't find a sufficiently relevant restaurant, dish, or recipe in the indexed data or current web evidence for this request."
    candidates = {str(item["id"]): item for item in result.get("candidates", [])}
    response = result["recommendations"]
    lines = []
    for recommendation in sorted(response.recommendations, key=lambda item: item.rank)[:3]:
        candidate = candidates.get(recommendation.candidate_id)
        if candidate is None:
            raise ValueError(
                f"Recommendation {recommendation.candidate_id!r} is not present in workflow candidates"
            )
        record = candidate.get("record", {})
        name = record.get("name") or record.get("name_vi") or record.get("title") or recommendation.candidate_id
        note = ""
        if candidate.get("match_type") == "relaxed":
            missed = ", ".join(candidate.get("preference_mismatches", []))
            note = f" (closest match; differs on {missed})" if missed else " (closest match)"
        if candidate.get("dietary_unknown"):
            note += " (dietary suitability unverified: " + ", ".join(candidate["dietary_unknown"]) + ")"
        source_url = record.get("source_url") or candidate.get("source_url")
        source = f" [Source]({source_url})" if source_url else ""
        lines.append(f"{recommendation.rank}. **{name}** — {recommendation.reason}{note}{source}")
    return "\n\n".join(lines) if lines else "No grounded recommendation was produced."


def handle_message(message, workflow: RecommendationWorkflow, confirmed_image_concept=None) -> str:
    try:
        if isinstance(message,dict):
            files = message.get('files') or []
            if len(files)>1:
                raise WorkflowError('Mỗi query chỉ nhận một ảnh.')
            query = message.get('text') or ''
            image = files[0] if files else None
            if isinstance(image,dict):
                image = image.get('path')
            return format_workflow_result(workflow.recommend(query,query_image=image,
                                          confirmed_image_concept=confirmed_image_concept))
        return format_workflow_result(workflow.recommend(message))
    except (WorkflowError,ValueError) as exc:
        return f"I could not complete the recommendation: {exc}"


def create_app(workflow: RecommendationWorkflow | None = None, *, retrieval_only: bool = False):
    import gradio as gr

    runtime = workflow or build_runtime(retrieval_only=retrieval_only)

    def chat(message, history, confirmed_concept):
        del history
        return handle_message(message, runtime, confirmed_concept)

    with gr.Blocks(title="Multimodal Food Recommender") as app:
        gr.Markdown("# Multimodal Food Recommender")
        gr.Markdown('Nhập text, một ảnh món ăn, hoặc cả hai. Nếu yêu cầu khác món trong ảnh, hãy xác nhận đúng món trước khi loại.')
        concepts = getattr(runtime,'image_concepts',{})
        confirmed = gr.Dropdown(choices=[(name,cid) for cid,name in sorted(concepts.items())],
                                value=None,label='Tôi xác nhận món trong ảnh (chỉ chọn khi biết chắc)',allow_custom_value=False)
        textbox = gr.MultimodalTextbox(file_types=['image'],file_count='single')
        previous_files = gr.State([])
        def reset_confirmation(message,previous):
            files = (message or {}).get('files') or []
            paths = [f.get('path') if isinstance(f,dict) else f for f in files]
            return (gr.update(value=None) if paths!=previous else gr.skip()),paths
        textbox.change(fn=reset_confirmation,inputs=[textbox,previous_files],
                       outputs=[confirmed,previous_files],queue=False)
        gr.ChatInterface(fn=chat,multimodal=True,
                         textbox=textbox,
                         additional_inputs=[confirmed])
    return app
