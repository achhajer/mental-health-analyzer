"""
Main FastAPI application.
- Loads model at startup via lifespan handler.
- Serves POST /predict and GET /health.
- Mounts the frontend as static files.
- Enables CORS for all origins.
"""

import logging
import sys
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from config import HOST, PORT
from model_loader import load_model
from routes.predict import router as predict_router

# --- Logging ---
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    stream=sys.stdout,
)
logger = logging.getLogger(__name__)


# --- Lifespan ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        logger.info("Starting up — loading model and tokenizer...")
        load_model()
        logger.info("Model loaded. Server is ready.")
    except FileNotFoundError as e:
        logger.error("MODEL NOT FOUND: %s", e)
        logger.error("The server will start but /predict will fail until the model is available.")
    except Exception as e:
        logger.error("Failed to load model: %s", e)
        logger.error("The server will start but /predict will fail.")
    yield
    logger.info("Shutting down.")


# --- App ---
app = FastAPI(
    title="Mental Health Text Analyzer API",
    version="1.0.0",
    description=(
        "AI-assisted text pattern analysis for mental health screening. "
        "Provides estimated category probabilities — NOT a medical diagnosis."
    ),
    lifespan=lifespan,
)

# --- CORS ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Health Check ---
@app.get("/health")
async def health():
    """Simple health check endpoint."""
    return {"status": "ok"}

# --- Routes ---
app.include_router(predict_router)

# --- Serve Frontend ---
FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"
if FRONTEND_DIR.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
    logger.info("Serving frontend from %s", FRONTEND_DIR)
else:
    logger.warning("Frontend directory not found at %s — skipping static mount.", FRONTEND_DIR)


# --- Direct execution ---
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host=HOST, port=PORT, reload=True)
