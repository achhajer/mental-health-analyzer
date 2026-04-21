"""
Model loader.
Loads tokenizer and model once; caches globally for reuse.
"""

import logging
from pathlib import Path
from transformers import RobertaTokenizer, RobertaForSequenceClassification
from config import MODEL_DIR, NUM_LABELS

logger = logging.getLogger(__name__)

_tokenizer = None
_model = None


def load_model():
    """
    Load the RoBERTa tokenizer and fine-tuned classifier.
    Called once at startup via the FastAPI lifespan handler.
    """
    global _tokenizer, _model

    if _tokenizer is not None and _model is not None:
        logger.info("Model already loaded — returning cached instances.")
        return _tokenizer, _model

    model_path = Path(MODEL_DIR)
    if not model_path.exists():
        raise FileNotFoundError(
            f"Model directory not found at '{model_path}'. "
            "Place your fine-tuned RoBERTa weights in backend/saved_model/."
        )

    logger.info("Loading tokenizer from %s ...", model_path)
    _tokenizer = RobertaTokenizer.from_pretrained(str(model_path))

    logger.info("Loading model from %s with %d labels ...", model_path, NUM_LABELS)
    _model = RobertaForSequenceClassification.from_pretrained(
        str(model_path),
        num_labels=NUM_LABELS,
    )
    _model.eval()

    logger.info("Model and tokenizer loaded successfully.")
    return _tokenizer, _model


def get_model():
    """Return the cached (tokenizer, model) tuple."""
    if _tokenizer is None or _model is None:
        raise RuntimeError(
            "Model is not loaded. Did the server start correctly? "
            "Check that saved_model/ contains valid weights."
        )
    return _tokenizer, _model
