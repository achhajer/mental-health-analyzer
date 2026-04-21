# Deployment Notes

## Option 1: Render (Recommended for students)

1. Push your repo to GitHub (exclude `saved_model/*.bin` via `.gitignore`).
2. Upload model weights to a cloud bucket (e.g., Google Drive, S3) and download at startup, OR use Git LFS.
3. Create a **Web Service** on [render.com](https://render.com).
4. Set the following:
   - **Build Command:** `pip install -r backend/requirements.txt`
   - **Start Command:** `cd backend && uvicorn app:app --host 0.0.0.0 --port $PORT`
   - **Environment Variables:** `MODEL_DIR`, `PORT`
5. Render's free tier has limited RAM — a quantized or smaller model may be necessary.

---

## Option 2: Railway

1. Connect your GitHub repo at [railway.app](https://railway.app).
2. Add a `Procfile` in the project root:
   ```
   web: cd backend && uvicorn app:app --host 0.0.0.0 --port $PORT
   ```
3. Set environment variables in Railway dashboard.
4. Railway provides more RAM than Render's free tier.

---

## Option 3: AWS EC2

1. Launch an EC2 instance (t3.medium or better for model inference).
2. SSH in:
   ```bash
   ssh -i your-key.pem ubuntu@<your-ip>
   ```
3. Install dependencies:
   ```bash
   sudo apt update && sudo apt install python3-pip -y
   git clone <your-repo>
   cd mental-health-analyzer/backend
   pip install -r requirements.txt
   ```
4. Run:
   ```bash
   uvicorn app:app --host 0.0.0.0 --port 8000
   ```
5. Open port 8000 in the EC2 security group.
6. For production, use a reverse proxy (Nginx) and process manager (systemd or PM2 with `uvicorn`).

---

## General Tips

- **Model size:** RoBERTa-base is ~500 MB. Use `model.safetensors` format where possible.
- **Cold starts:** First request after deploy will be slow due to model loading. The lifespan handler pre-loads.
- **HTTPS:** All hosted platforms above support HTTPS by default.
- **Scaling:** For high traffic, consider GPU instances or model serving (e.g., TorchServe, Triton).
