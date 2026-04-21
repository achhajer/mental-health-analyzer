"""
Configuration module.
Centralizes paths, label mappings, and model settings.
"""

import os
from pathlib import Path

# --- Paths ---
BASE_DIR = Path(__file__).resolve().parent
MODEL_DIR = os.getenv("MODEL_DIR", str(BASE_DIR / "saved_model"))

# --- Server ---
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", 8000))

# --- Model Settings ---
MODEL_NAME = "roberta-base"
MAX_LENGTH = 128
NUM_LABELS = 7

# --- Label Mapping (must match training order) ---
LABEL_MAP: dict[int, str] = {
    0: "ADHD",
    1: "Anxiety",
    2: "Autism",
    3: "BPD",
    4: "Depression",
    5: "PTSD",
    6: "CasualConversation",
}

# --- Safety ---
DISCLAIMER = (
    "This is an AI screening aid, not a medical diagnosis. "
    "Please consult a qualified healthcare professional for clinical evaluation."
)
