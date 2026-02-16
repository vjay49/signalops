from pydantic import BaseModel, Field
from typing import Optional, List, Dict
import time

class IQRawEvent(BaseModel):
    event_id: str
    device_id: str
    ts_ms: int = Field(default_factory=lambda: int(time.time() * 1000))
    sample_rate_hz: int
    center_freq_hz: float
    iq: List[List[float]] #optimize later
    meta: Dict[str, str] = Field(default_factory=dict)

class FeatureEvent(BaseModel):
    event_id: str
    device_id: str
    ts_ms: int
    features: Dict[str, float]
    meta: Dict[str, str] = Field(default_factory=dict)

class SeparatedEvent(BaseModel):
    event_id: str
    device_id: str
    ts_ms: int
    separated_sources: List[List[List[float]]] # list of sources, each is [[i,q],...]
    sep_quality: Dict[str, float] = Field(default_factory=dict)
    meta: Dict[str, str] = Field(default_factory=dict)

class ModulationPrediction(BaseModel):
    event_id: str
    device_id: str
    ts_ms: int
    modulation: str
    confidence: float
    probs: Dict[str, float] = Field(default_factory=dict)
    embedding: Optional[List[float]] = None
    meta: Dict[str, str] = Field(default_factory=dict)

class ClassicMLPrediction(BaseModel):
    event_id: str
    device_id: str
    ts_ms: int
    target_name: str
    value: float
    meta: Dict[str, str] = Field(default_factory=dict)