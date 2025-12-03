from __future__ import annotations

from pydantic import BaseModel, Field
from typing import List, Any, Dict


class Feature(BaseModel):
    type: str = Field(default="Feature")
    geometry: Dict[str, Any]
    properties: Dict[str, Any]


class FeatureCollection(BaseModel):
    type: str = Field(default="FeatureCollection")
    features: List[Feature] = []
