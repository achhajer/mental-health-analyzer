"""
Prediction route — POST /predict.
"""

import logging
from fastapi import APIRouter, HTTPException
from schemas import PredictRequest, PredictResponse, ErrorResponse
from inference import run_inference
from model_loader import get_model

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post(
    "/predict",
    response_model=PredictResponse,
    responses={
        422: {"description": "Validation error"},
        500: {"model": ErrorResponse},
    },
    summary="Analyze text for mental health category probabilities",
)
async def predict(request: PredictRequest):
    """Run the classifier and return sorted probabilities for all 7 categories."""
    try:
        tokenizer, model = get_model()
        # The new run_inference returns the full result dictionary
        result = run_inference(request.text, model, tokenizer)
        return PredictResponse(**result)

    except Exception as e:
        logger.exception("Prediction failed.")
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
