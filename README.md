# 🧠 Signal — Mental Health Text Analysis

A web application that uses a fine-tuned **RoBERTa** deep learning model to analyze user-written stories and estimate how strongly they match seven mental health–related text categories.

> **⚠️ Important:** This is an AI-powered screening aid built for educational purposes.  
> It is **not** a medical diagnostic tool. Professional clinical evaluation is always necessary.

---

## ✨ Features

- **Story-based analysis** — users describe their thoughts and feelings in free-form text.
- **7-category probability output** — sorted, visual probability bars for every category.
- **Contextual interpretation** — automatic notes for low certainty, mixed signals, or casual text.
- **Safety-first design** — every response includes a disclaimer; wording avoids diagnostic language.
- **Responsive, accessible UI** — mobile-first layout with semantic HTML, keyboard navigation, and focus states.
- **Interactive API docs** — auto-generated Swagger UI at `/docs`.

---

## 🛠️ Tech Stack

| Layer     | Technology |
|-----------|------------|
| Frontend  | HTML5, CSS3 (vanilla), JavaScript (ES6+) |
| Backend   | Python, FastAPI, Uvicorn |
| ML Model  | RoBERTa (`roberta-base`), PyTorch, Hugging Face Transformers |
| Validation| Pydantic v2 |

---

## 📁 Folder Structure

```
mental-health-analyzer/
├── frontend/
│   ├── index.html              # One-page app layout
│   ├── style.css               # CSS custom properties, responsive design
│   ├── script.js               # Fetch API, result rendering, state management
│   └── assets/
│       ├── logo.svg
│       ├── icons/              # info, alert, brain, shield SVGs
│       └── images/
│           └── hero-illustration.svg
│
├── backend/
│   ├── app.py                  # FastAPI entry point, CORS, lifespan
│   ├── config.py               # Environment variables, label map, constants
│   ├── schemas.py              # Pydantic request/response models
│   ├── model_loader.py         # Singleton tokenizer & model loader
│   ├── inference.py            # Tokenize → predict → softmax → sort
│   ├── utils.py                # Interpretation helpers
│   ├── test_api.py             # Manual API test script
│   ├── requirements.txt
│   ├── routes/
│   │   └── predict.py          # POST /predict endpoint
│   └── saved_model/            # Fine-tuned RoBERTa weights (not committed)
│       ├── config.json
│       ├── tokenizer_config.json
│       ├── vocab.json
│       ├── merges.txt
│       └── pytorch_model.bin
│
├── docs/
│   ├── api-contract.md         # Full endpoint specification
│   └── deployment-notes.md     # Render / Railway / EC2 guides
│
├── .gitignore
└── README.md
```

---

## 🤖 Model Overview

The classifier is based on **RoBERTa** (`roberta-base`), a robust pre-trained transformer model. It was fine-tuned on labelled text samples across 7 categories using standard sequence classification.

**Inference pipeline:**

```
User text → RobertaTokenizer → RobertaForSequenceClassification → logits → softmax → probabilities
```

**Preprocessing (must match training):**

| Setting       | Value         |
|---------------|---------------|
| `truncation`  | `True`        |
| `padding`     | `"max_length"`|
| `max_length`  | `128`         |

---

## 🏷️ Label Descriptions

| Index | Label              | Description |
|-------|--------------------|-------------|
| 0     | ADHD               | Patterns associated with attention-deficit/hyperactivity themes |
| 1     | Anxiety            | Patterns associated with worry, nervousness, panic |
| 2     | Autism             | Patterns associated with autism spectrum–related experiences |
| 3     | BPD                | Patterns associated with borderline personality themes |
| 4     | Depression         | Patterns associated with low mood, hopelessness, fatigue |
| 5     | PTSD               | Patterns associated with trauma and post-traumatic stress |
| 6     | CasualConversation | General, neutral conversational text with no strong clinical signal |

---

## ⚕️ Safety Disclaimer

This application:

- **Does not diagnose** any mental health condition.
- Provides **AI-estimated text pattern probabilities** only.
- Should **never** replace professional clinical evaluation.
- Uses phrases like *"strongest match"*, *"pattern similarity"*, and *"AI-estimated probability"* — never *"you have"* or *"diagnosis"*.

If you are in crisis, please contact your local emergency services or a crisis helpline immediately.

---

## 🚀 Getting Started

### Prerequisites

- Python 3.9 or higher
- pip
- A fine-tuned RoBERTa model (weights in `backend/saved_model/`)

### 1. Install Backend Dependencies

```bash
cd mental-health-analyzer/backend
pip install -r requirements.txt
```

### 2. Add Model Weights

Place your fine-tuned model files inside `backend/saved_model/`:

```
saved_model/
├── config.json
├── tokenizer_config.json
├── special_tokens_map.json
├── vocab.json
├── merges.txt
└── pytorch_model.bin
```

### 3. Run the Server

```bash
cd mental-health-analyzer/backend
python app.py
```

The server starts on **http://localhost:8000**.  
The frontend is served automatically at the root URL.

### 4. Open in Browser

Navigate to **http://localhost:8000** — you should see the Signal interface.

---

## 📡 API Usage

### Health Check

```bash
curl http://localhost:8000/health
# → { "status": "ok" }
```

### Predict

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"text": "I have been feeling very anxious and unable to sleep for weeks."}'
```

### Example Response

```json
{
  "success": true,
  "predictions": [
    { "label": "Anxiety",            "probability": 0.452 },
    { "label": "Depression",         "probability": 0.218 },
    { "label": "PTSD",              "probability": 0.121 },
    { "label": "BPD",               "probability": 0.087 },
    { "label": "ADHD",              "probability": 0.062 },
    { "label": "Autism",            "probability": 0.041 },
    { "label": "CasualConversation", "probability": 0.019 }
  ],
  "top_label": "Anxiety",
  "message": "Prediction generated successfully.",
  "interpretation": "The strongest pattern match was with Anxiety...",
  "disclaimer": "This is an AI screening aid, not a medical diagnosis."
}
```

### Frontend Fetch Example

```javascript
const res = await fetch('/predict', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text: storyTextarea.value }),
});
const data = await res.json();
// data.predictions, data.top_label, data.interpretation
```

### Interactive Docs

Visit **http://localhost:8000/docs** for the auto-generated Swagger UI.

---

## 🔧 Troubleshooting

| Problem | Solution |
|---------|----------|
| `FileNotFoundError: Model directory not found` | Place model weights in `backend/saved_model/` |
| `422 Validation Error` on submit | Ensure text is between 10 and 5 000 characters |
| Frontend shows "Analysis could not be completed" | Check that the backend is running on port 8000 |
| Server starts but `/predict` returns 500 | Check terminal logs — model may have failed to load |
| CORS errors in browser console | The backend enables `allow_origins=["*"]` by default; verify the server is running |
| Slow first prediction | Normal — the model loads into memory on first use |

---

## 🔮 Future Improvements

- [ ] Add user authentication and session history
- [ ] Integrate speech-to-text input
- [ ] Store anonymized analytics in a database
- [ ] Add explainability (attention visualizations)
- [ ] Support multilingual input
- [ ] Deploy with Docker and CI/CD
- [ ] Add unit and integration test suite
- [ ] Implement rate limiting for production use

---

## 📄 Environment Variables

| Variable    | Default                | Description |
|-------------|------------------------|-------------|
| `MODEL_DIR` | `backend/saved_model/` | Path to model weights |
| `HOST`      | `0.0.0.0`              | Server bind address |
| `PORT`      | `8000`                 | Server port |

---

## 📝 License

For educational and demonstrational purposes only.  
Built as a final-year / portfolio project.

---

<p align="center">
  <em>Signal — See patterns, seek support, stay informed.</em>
</p>
