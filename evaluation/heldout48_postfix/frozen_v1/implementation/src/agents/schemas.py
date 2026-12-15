from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field
from typing import Literal


class StrictConstraints(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    cuisine: list[str] | None = None
    budget: str | None = None
    price: str | None = None
    location: str | None = None
    dietary_preferences: list[str] | None = None
    dish_form: Literal["roll", "soup", "noodle"] | None = None
    serving_temperature: Literal["hot", "cold", "room_temperature", "warm"] | None = None
    low_spice_confirmed: bool | None = None
    requested_dish: str | None = None
    different_from_image: bool | None = None
    min_protein_g_per_serving: float | None = Field(default=None, ge=0, allow_inf_nan=False)
    max_price_vnd_per_serving: float | None = Field(default=None, ge=0, allow_inf_nan=False)
    price_limit_inclusive: bool | None = None
    allergen_free: list[str] | None = None
    verified_pickup_address: bool | None = None
    pickup_location: str | None = None


class UserPreferences(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    cuisine: list[str] = Field(default_factory=list)
    budget: str | None = None
    atmosphere: list[str] = Field(default_factory=list)
    dietary_preferences: list[str] = Field(default_factory=list)
    location: str | None = None
    dish_form: Literal["roll", "soup", "noodle"] | None = None
    serving_temperature: Literal["hot", "cold", "room_temperature", "warm"] | None = None
    light_meal_fit: bool | None = None
    delicate_flavor: bool | None = None
    strict_constraints: StrictConstraints = Field(default_factory=StrictConstraints)


class ProfileOutput(BaseModel):
    summary: str
    priorities: list[str] = Field(default_factory=list)


class AnalysisOutput(BaseModel):
    summary: str
    signals: list[str] = Field(default_factory=list)


class Recommendation(BaseModel):
    candidate_id: str
    reason: str
    rank: int = Field(ge=1)


class RecommendationResponse(BaseModel):
    recommendations: list[Recommendation] = Field(default_factory=list)
