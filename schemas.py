from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime

class IngestRequest(BaseModel):
    energy_usage: float
    time: datetime
    temperature: float
    tariff: float

class RecommendationResponse(BaseModel):
    recommended_action: str
    expected_savings: float
    confidence_score: float
    context: Dict[str, Any]

class OutcomeRequest(BaseModel):
    action_taken: str
    actual_savings: float
    context: Dict[str, Any]
    predicted_savings: float

class HindsightMemoryResponse(BaseModel):
    id: int
    timestamp: datetime
    action_taken: str
    predicted_savings: float
    actual_savings: float
    success_score: float
    
    model_config = {"from_attributes": True}
