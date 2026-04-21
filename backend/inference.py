"""
Inference module for 7-class RoBERTa mental health text classifier.

Provides granular functions for tokenizer/model loading, preprocessing,
prediction, response building, and interpretation.
"""

import torch
import torch.nn.functional as F
from typing import Dict, List, Tuple, Optional
from transformers import RobertaTokenizer, RobertaForSequenceClassification

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

MAX_LENGTH = 128

LABEL_MAP: Dict[int, str] = {
    0: "ADHD",
    1: "Anxiety",
    2: "Autism",
    3: "BPD",
    4: "Depression",
    5: "PTSD",
    6: "CasualConversation",
}

DISCLAIMER = (
    "This is an AI screening aid, not a medical diagnosis. "
    "Please consult a qualified healthcare professional for clinical evaluation."
)

# ---------------------------------------------------------------------------
# Loading
# ---------------------------------------------------------------------------

def load_tokenizer(model_path: str) -> RobertaTokenizer:
    """
    Load the RoBERTa tokenizer from a local directory.

    Args:
        model_path: Path to the directory containing tokenizer files
                    (vocab.json, merges.txt, tokenizer_config.json, etc.).

    Returns:
        A ready-to-use RobertaTokenizer instance.
    """
    return RobertaTokenizer.from_pretrained(model_path)


def load_model(
    model_path: str,
    device: str = "cpu",
) -> RobertaForSequenceClassification:
    """
    Load the fine-tuned RoBERTa classifier and move it to the target device.

    Args:
        model_path: Path to the directory containing model weights
                    (pytorch_model.bin / model.safetensors and config.json).
        device:     Target device string ("cpu", "cuda", "cuda:0", etc.).

    Returns:
        The model in evaluation mode on the specified device.
    """
    model = RobertaForSequenceClassification.from_pretrained(
        model_path,
        num_labels=len(LABEL_MAP),
    )
    model.to(device)
    model.eval()
    return model

# ---------------------------------------------------------------------------
# Preprocessing
# ---------------------------------------------------------------------------

def preprocess_text(
    text: str,
    tokenizer: RobertaTokenizer,
) -> Dict[str, torch.Tensor]:
    """
    Tokenize raw text using the same settings used during training.

    Args:
        text:      The user's written story.
        tokenizer: A loaded RobertaTokenizer.

    Returns:
        Dictionary of input tensors (input_ids, attention_mask).
    """
    return tokenizer(
        text,
        truncation=True,
        padding="max_length",
        max_length=MAX_LENGTH,
        return_tensors="pt",
    )

# ---------------------------------------------------------------------------
# Prediction
# ---------------------------------------------------------------------------

def predict_probabilities(
    text: str,
    model: RobertaForSequenceClassification,
    tokenizer: RobertaTokenizer,
    device: str = "cpu",
) -> List[float]:
    """
    Run a forward pass and return softmax probabilities for all 7 classes.

    Args:
        text:      The user's story.
        model:     The fine-tuned classifier (in eval mode).
        tokenizer: The matching tokenizer.
        device:    Device the model lives on.

    Returns:
        A list of 7 Python floats (one per label, indexed by LABEL_MAP).
    """
    inputs = preprocess_text(text, tokenizer)
    inputs = {k: v.to(device) for k, v in inputs.items()}

    with torch.no_grad():
        outputs = model(**inputs)

    probabilities = F.softmax(outputs.logits, dim=-1).squeeze()
    return probabilities.cpu().tolist()

# ---------------------------------------------------------------------------
# Response Building
# ---------------------------------------------------------------------------

def build_prediction_response(
    probabilities: List[float],
) -> Dict:
    """
    Convert raw probability list into a structured prediction response.

    Behaviour:
    - Maps each index to its human-readable label via LABEL_MAP.
    - Sorts predictions descending by probability.
    - Identifies the top_label.
    - Generates a contextual interpretation note.
    - Attaches the safety disclaimer.

    Args:
        probabilities: List of 7 floats from predict_probabilities().

    Returns:
        A dictionary with keys: success, predictions, top_label,
        interpretation, disclaimer.
    """
    # Build sorted prediction list
    predictions = [
        {"label": LABEL_MAP[i], "probability": float(p)}
        for i, p in enumerate(probabilities)
    ]
    predictions.sort(key=lambda x: x["probability"], reverse=True)

    top_label = predictions[0]["label"]
    top_prob = predictions[0]["probability"]

    interpretation = _generate_interpretation(top_label, top_prob, predictions)

    return {
        "success": True,
        "predictions": predictions,
        "top_label": top_label,
        "message": "Prediction generated successfully.",
        "interpretation": interpretation,
        "disclaimer": DISCLAIMER,
    }

# ---------------------------------------------------------------------------
# Interpretation Helpers
# ---------------------------------------------------------------------------

def _generate_interpretation(
    top_label: str,
    top_prob: float,
    predictions: List[Dict],
) -> str:
    """
    Return a contextual interpretation note based on the confidence spread.

    Rules (evaluated in order):
    1. CasualConversation is top  →  general conversational match note.
    2. Top probability < 0.25     →  low certainty note.
    3. Top two within 0.10        →  mixed signal note.
    4. Otherwise                  →  standard strongest-match note.

    Args:
        top_label:   The highest-scoring label.
        top_prob:    The highest probability value.
        predictions: Sorted prediction list (descending).

    Returns:
        A plain-English interpretation string.
    """
    if top_label == "CasualConversation":
        return (
            "Your text most closely resembles general conversational language. "
            "The model did not detect strong patterns associated with "
            "the disorder-focused categories."
        )

    if top_prob < 0.25:
        return (
            "Low certainty — probabilities are spread thinly across categories. "
            "The text does not strongly resemble any single trained category."
        )

    if len(predictions) >= 2:
        second_prob = predictions[1]["probability"]
        if (top_prob - second_prob) < 0.10:
            return (
                f"Mixed signal — {predictions[0]['label']} and "
                f"{predictions[1]['label']} have similar probabilities, "
                "which may reflect overlapping themes in your text."
            )

    return (
        f"The strongest pattern match was with {top_label}. "
        "This reflects text-pattern similarity only and is not clinical advice."
    )

# ---------------------------------------------------------------------------
# Convenience (single-call entrypoint)
# ---------------------------------------------------------------------------

def run_inference(
    text: str,
    model: RobertaForSequenceClassification,
    tokenizer: RobertaTokenizer,
    device: str = "cpu",
) -> Dict:
    """
    Full pipeline: preprocess → predict → build response.

    This is the recommended single-call entrypoint for route handlers.

    Args:
        text:      The user's story.
        model:     Loaded classifier.
        tokenizer: Loaded tokenizer.
        device:    Device string.

    Returns:
        Complete prediction response dictionary.
    """
    probs = predict_probabilities(text, model, tokenizer, device)
    return build_prediction_response(probs)
