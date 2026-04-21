"""
Utility helpers for interpretation text.
"""

from typing import List
from schemas import PredictionItem


def generate_interpretation(top_label: str, predictions: List[PredictionItem]) -> str:
    """Return a contextual interpretation note based on confidence spread."""
    top_prob = predictions[0].probability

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

    if len(predictions) >= 2 and (top_prob - predictions[1].probability) < 0.10:
        return (
            f"Mixed signal — {predictions[0].label} and {predictions[1].label} "
            "have similar probabilities, which may reflect overlapping themes."
        )

    return (
        f"The strongest pattern match was with {top_label}. "
        "This reflects text-pattern similarity only and is not clinical advice."
    )
