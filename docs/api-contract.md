# API Contract — Mental Health Text Analyzer

> All outputs are **AI-estimated screening probabilities** produced by a fine-tuned RoBERTa classifier.  
> They are **not** medical diagnoses.

**Base URL:** `http://localhost:8000`

---

## `GET /health`

Simple health/readiness check.

### Response `200`

```json
{ "status": "ok" }
```

### curl

```bash
curl http://localhost:8000/health
```

---

## `POST /predict`

Submit a user-written story and receive a probability distribution over 7 trained categories, sorted descending.

### Request

| Field  | Type   | Required | Constraints        |
|--------|--------|----------|--------------------|
| `text` | string | ✅       | 10 – 5 000 chars   |

```json
{
  "text": "I have been feeling very anxious and overwhelmed lately..."
}
```

### Success Response `200`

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
  "interpretation": "The strongest pattern match was with Anxiety. This reflects text-pattern similarity only and is not clinical advice.",
  "disclaimer": "This is an AI screening aid, not a medical diagnosis."
}
```

### Response Fields

| Field             | Type     | Description |
|-------------------|----------|-------------|
| `success`         | bool     | `true` on successful inference |
| `predictions`     | array    | All **7** categories, sorted descending by probability |
| `predictions[].label` | string | Human-readable category name |
| `predictions[].probability` | float | Softmax probability (0 – 1) from the RoBERTa classifier |
| `top_label`       | string   | The label with the highest probability |
| `message`         | string   | Status message |
| `interpretation`  | string   | Contextual note (see rules below) |
| `disclaimer`      | string   | Safety disclaimer — always present |

### Interpretation Rules

| Condition | Note |
|-----------|------|
| `CasualConversation` is top | "general conversational language" — no strong disorder patterns detected |
| Top probability < 0.25 | "Low certainty" — scores spread thinly across categories |
| Top two within 0.10 of each other | "Mixed signal" — overlapping themes |
| Otherwise | Standard "strongest pattern match" note |

### Validation Error `422`

Returned when input fails Pydantic validation (e.g. text too short or missing).

```json
{
  "detail": [
    {
      "loc": ["body", "text"],
      "msg": "String should have at least 10 characters",
      "type": "string_too_short"
    }
  ]
}
```

### Server Error `500`

Returned when inference fails unexpectedly.

```json
{
  "detail": "Model is not loaded. Did the server start correctly?"
}
```

---

## Labels

All 7 labels are always returned. The mapping matches the model's training order:

| Index | Label              | Type |
|-------|--------------------|------|
| 0     | ADHD               | Disorder category |
| 1     | Anxiety            | Disorder category |
| 2     | Autism             | Disorder category |
| 3     | BPD                | Disorder category |
| 4     | Depression         | Disorder category |
| 5     | PTSD               | Disorder category |
| 6     | CasualConversation | Neutral / low-risk |

---

## Examples

### curl

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"text": "I have been feeling very anxious and unable to sleep for weeks."}'
```

### PowerShell

```powershell
$body = '{"text": "I have been feeling very anxious and unable to sleep for weeks."}'
Invoke-RestMethod -Uri "http://localhost:8000/predict" `
  -Method Post -Body $body -ContentType "application/json"
```

### Frontend (vanilla JS)

```javascript
async function analyzeStory(text) {
    const response = await fetch('/predict', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text }),
    });

    if (!response.ok) throw new Error(`Server error: ${response.status}`);

    const data = await response.json();
    // data.predictions  — sorted array of { label, probability }
    // data.top_label     — highest probability label
    // data.interpretation — contextual note
    return data;
}
```

---

## CORS & Local Development

- The backend enables **CORS for all origins** (`allow_origins=["*"]`), so the frontend can fetch from any host during development.
- The FastAPI app **serves the frontend** as static files at `/` when the `frontend/` directory exists alongside `backend/`.
- Interactive API docs are available at **`/docs`** (Swagger UI) and **`/redoc`**.
- To start the server: `cd backend && python app.py` → listens on `http://localhost:8000`.
