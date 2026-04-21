"""
Pydantic schemas for request validation and response serialization.
"""

from pydantic import BaseModel, Field
from typing import List, Optional


class PredictRequest(BaseModel):
    """Incoming prediction request."""
    text: str = Field(
        ...,
        min_length=10,
        max_length=5000,
        description="The user's written story to analyze (10–5000 chars).",
    )


class PredictionItem(BaseModel):
    """A single category probability."""
    label: str
    probability: float = Field(..., ge=0.0, le=1.0)


class PredictResponse(BaseModel):
    """Prediction response returned to the frontend."""
    success: bool = True
    predictions: List[PredictionItem]
    top_label: str
    message: str = "Prediction generated successfully."
    disclaimer: str = "This is an AI screening aid, not a medical diagnosis."
    interpretation: Optional[str] = None


class ErrorResponse(BaseModel):
    """Standard error envelope."""
    success: bool = False
    error: str
    message: str = "An error occurred during prediction."
