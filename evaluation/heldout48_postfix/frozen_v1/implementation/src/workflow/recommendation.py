from __future__ import annotations

from typing import Callable, TypedDict

from src.agents.schemas import RecommendationResponse, UserPreferences
from src.retrieval.image_query import ImageQueryClarification
from src.retrieval.dish_constraints import resolve_dish_preferences
from src.retrieval.request_policy import (RequestBlocked, blocked_result,
    ensure_query_context, filter_evidence_candidates)


class WorkflowError(RuntimeError):
    """Controlled application-level workflow failure."""


class RecommendationState(TypedDict, total=False):
    query: str
    query_image: object
    confirmed_image_concept: str | None
    image_diagnostics: dict
    clarification: str
    evidence_message: str
    policy_diagnostics: dict
    preferences: UserPreferences
    profile: object
    candidates: list[dict]
    trends: object
    style: object
    nutrition: object
    recommendations: RecommendationResponse
    status: str


class RecommendationWorkflow:
    def __init__(
        self,
        *,
        preference_extractor: Callable[[str], UserPreferences],
        retrieve: Callable[[str, UserPreferences], list[dict]],
        profile_agent: Callable[[UserPreferences], object],
        trend_agent: Callable[[list[dict], UserPreferences], object],
        style_agent: Callable[[list[dict], UserPreferences], object],
        nutrition_agent: Callable[[list[dict], UserPreferences], object],
        recommender: Callable[[list[dict], dict, UserPreferences], RecommendationResponse],
    ):
        self.preference_extractor = preference_extractor
        self.retrieve = retrieve
        self.profile_agent = profile_agent
        self.trend_agent = trend_agent
        self.style_agent = style_agent
        self.nutrition_agent = nutrition_agent
        self.recommender = recommender

    def retrieve_state(self, state: dict) -> dict:
        details = {}
        preferences = state['preferences']
        kwargs = {}
        if state.get('query_image') is not None:
            kwargs = dict(query_image=state['query_image'],
                          confirmed_image_concept=state.get('confirmed_image_concept'),
                          image_diagnostics=details)
        try:
            preferences = resolve_dish_preferences(state['query'], state['preferences'])
            ensure_query_context(state['query'], state.get('query_image'), preferences)
            candidates = self.retrieve(state['query'], preferences, **kwargs)
            if candidates:
                candidates = filter_evidence_candidates(candidates,
                    preferences.strict_constraints.model_dump(exclude_none=True), state['query'])
        except RequestBlocked as exc:
            return {**blocked_result(exc), 'preferences': preferences}
        except ImageQueryClarification as exc:
            return dict(candidates=[],status='needs_clarification',clarification=str(exc),
                        image_diagnostics=exc.details)
        return dict(candidates=candidates,image_diagnostics=details,preferences=preferences)

    def recommend(self, query: str = '', *, query_image=None, confirmed_image_concept=None) -> dict:
        try:
            query = query or ''
            if not query.strip() and query_image is None:
                raise WorkflowError('Cần nhập text hoặc một ảnh query.')
            if confirmed_image_concept is not None and query_image is None:
                raise WorkflowError('Cần ảnh query để xác nhận concept trong ảnh.')
            ensure_query_context(query, query_image)
            preferences = self.preference_extractor(query) if query.strip() else UserPreferences()
            retrieved = self.retrieve_state(dict(query=query,preferences=preferences,query_image=query_image,
                                                 confirmed_image_concept=confirmed_image_concept))
            candidates = retrieved['candidates']
            preferences = retrieved.get('preferences', preferences)
            if not candidates:
                return {"query":query,"preferences":preferences,**retrieved,
                        "status":retrieved.get('status','no_match')}

            profile = self.profile_agent(preferences)
            analyses = {
                "user_query": query,
                "image_query": retrieved['image_diagnostics'],
                "trends": self.trend_agent(candidates, preferences),
                "style": self.style_agent(candidates, preferences),
                "nutrition": self.nutrition_agent(candidates, preferences),
            }
            recommendations = self.recommender(candidates, analyses, preferences)
            allowed = {str(candidate["id"]) for candidate in candidates}
            for recommendation in recommendations.recommendations:
                if recommendation.candidate_id not in allowed:
                    raise WorkflowError(
                        f"Recommendation candidate {recommendation.candidate_id!r} was not retrieved"
                    )
            return {
                "status": "ok",
                "query": query,
                "preferences": preferences,
                "profile": profile,
                "candidates": candidates,
                "analyses": analyses,
                "recommendations": recommendations,
                "image_diagnostics": retrieved['image_diagnostics'],
            }
        except RequestBlocked as exc:
            return {'query': query, **blocked_result(exc)}
        except WorkflowError:
            raise
        except Exception as exc:
            raise WorkflowError(f"Recommendation workflow failed: {exc}") from exc


class CompiledGraphWorkflow:
    def __init__(self, graph, *, retrieval_only=False, image_concepts=None):
        self.graph = graph
        self.retrieval_only = retrieval_only
        self.image_concepts = image_concepts or {}

    def recommend(self, query: str = '', *, query_image=None, confirmed_image_concept=None) -> dict:
        try:
            query = query or ''
            if not query.strip() and query_image is None:
                raise WorkflowError('Cần nhập text hoặc một ảnh query.')
            if confirmed_image_concept is not None and query_image is None:
                raise WorkflowError('Cần ảnh query để xác nhận concept trong ảnh.')
            ensure_query_context(query, query_image)
            state = dict(query=query,query_image=query_image,confirmed_image_concept=confirmed_image_concept)
            options = {'interrupt_after':['retrieve']} if self.retrieval_only else {}
            result = self.graph.invoke(state, **options)
            if self.retrieval_only:
                result.setdefault('status','retrieval_only' if result.get('candidates') else 'no_match')
            return result
        except RequestBlocked as exc:
            return {'query': query, **blocked_result(exc)}
        except WorkflowError:
            raise
        except Exception as exc:
            raise WorkflowError(f"Recommendation workflow failed: {exc}") from exc


def build_recommendation_graph(workflow: RecommendationWorkflow):
    """Build a LangGraph representation of the workflow for runtime orchestration."""
    try:
        from langgraph.graph import END, START, StateGraph
    except ImportError as exc:
        raise ImportError(
            "LangGraph is required at runtime. Install dependencies with `pip install -r requirements.txt`."
        ) from exc

    graph = StateGraph(RecommendationState)

    def extract(state: RecommendationState):
        return {"preferences": workflow.preference_extractor(state["query"]) if state["query"].strip() else UserPreferences()}

    def retrieve(state: RecommendationState):
        return workflow.retrieve_state(state)

    def profile(state: RecommendationState):
        if not state["candidates"]:
            return {"status": state.get('status','no_match')}
        return {"profile": workflow.profile_agent(state["preferences"])}

    def trends(state: RecommendationState):
        if not state["candidates"]:
            return {}
        return {"trends": workflow.trend_agent(state["candidates"], state["preferences"])}

    def style(state: RecommendationState):
        if not state["candidates"]:
            return {}
        return {"style": workflow.style_agent(state["candidates"], state["preferences"])}

    def nutrition(state: RecommendationState):
        if not state["candidates"]:
            return {}
        return {"nutrition": workflow.nutrition_agent(state["candidates"], state["preferences"])}

    def final(state: RecommendationState):
        if not state["candidates"]:
            return {"status": state.get('status','no_match')}
        analyses = {
            "user_query": state["query"],
            "image_query": state.get('image_diagnostics',{}),
            "trends": state.get("trends"),
            "style": state.get("style"),
            "nutrition": state.get("nutrition"),
        }
        return {
            "status": "ok",
            "recommendations": workflow.recommender(
                state["candidates"], analyses, state["preferences"]
            ),
        }

    graph.add_node("extract", extract)
    graph.add_node("retrieve", retrieve)
    graph.add_node("profile", profile)
    graph.add_node("trends", trends)
    graph.add_node("style", style)
    graph.add_node("nutrition", nutrition)
    graph.add_node("final", final)
    graph.add_edge(START, "extract")
    graph.add_edge("extract", "retrieve")
    analysis_nodes = ["profile", "trends", "style", "nutrition"]
    for node in analysis_nodes:
        graph.add_edge("retrieve", node)
    graph.add_edge(analysis_nodes, "final")
    graph.add_edge("final", END)
    return graph.compile()
