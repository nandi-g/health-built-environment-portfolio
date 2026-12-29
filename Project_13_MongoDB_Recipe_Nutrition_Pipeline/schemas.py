from __future__ import annotations

from typing import Literal
from pydantic import BaseModel, Field


class IngredientDoc(BaseModel):
    name: str = Field(min_length=1)
    qty: float = Field(gt=0)
    unit: str = Field(min_length=1)
    role: str = Field(min_length=1)


class PairingFlagsDoc(BaseModel):
    caffeinated_beverage_paired: bool = False
    notes: list[str] = Field(default_factory=list)


class RecipeDoc(BaseModel):
    recipe_id: str = Field(min_length=1)
    title: str = Field(min_length=1)
    servings: int = Field(ge=1)
    prep_minutes: int = Field(ge=0)
    dietary_tags: list[str] = Field(default_factory=list)
    timing_window: Literal["morning", "late_morning", "midday", "afternoon", "evening"]
    ingredients: list[IngredientDoc] = Field(min_length=1)
    pairing_flags: PairingFlagsDoc = Field(default_factory=PairingFlagsDoc)
