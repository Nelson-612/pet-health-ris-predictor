from typing import List, Optional, Literal
from pydantic import BaseModel, Field

Species = Literal["dog", "cat"]
Activity = Literal["low", "medium", "high"]
DietType = Literal["dry", "wet", "mixed"]
TreatFreq = Literal["low", "medium", "high"]
Size = Literal["small", "medium", "large"]
Sex = Literal["male", "female"]

class PetInput(BaseModel):
    species: Species
    age_years: float = Field(..., ge=0, le=30)
    weight_lbs: float = Field(..., ge=1, le=300)

    # optional but helpful for explanation
    size: Optional[Size] = None
    sex: Optional[Sex] = None
    neutered: Optional[bool] = None

    activity_level: Activity
    diet_type: DietType
    treats_frequency: TreatFreq

    # Body Condition Score (1–9). If user doesn't know, allow None.
    bcs: Optional[int] = Field(None, ge=1, le=9)

    symptoms: List[str] = []

class RiskResult(BaseModel):
    level: Literal["low", "medium", "high"]
    score: int = Field(..., ge=0, le=100)
    reasons: List[str]

class PredictResponse(BaseModel):
    obesity: RiskResult
    dental: RiskResult
    joint: RiskResult
    disclaimer: str
