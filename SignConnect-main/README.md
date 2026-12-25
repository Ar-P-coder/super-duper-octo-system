# SignConnect — mobile-ready development build

Two-way Indian Sign Language communication assistant (React/Vite + Flask + SQLite + MediaPipe).

## Important capability statement
This archive makes the navigation and starter workflows interactive, adds a Flask API for camera-frame hand landmarks, labelled sample collection, vocabulary lookup, conversation storage and corrections, and provides a training script. **It does not contain a trained ISL model or verified ISL media.** The 12 starter labels are placeholders for a curated vocabulary, not a claim that the included data correctly represents those signs. No test recordings are treated as real training examples. The camera endpoint reports landmarks separately from recognition; a prediction is only returned after a model has been trained and installed.

A single-hand static-pose classifier cannot reliably translate moving signs, two-handed signs, facial grammar or complete ISL sentences. Validate sign labels and collected examples with fluent ISL users/teachers before claiming accuracy.

## Run locally
Requirements: Python 3.11, Node.js LTS/npm.

### Backend (terminal 1)
```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python app.py
```
Health: `http://127.0.0.1:5000/api/health`

### Frontend (terminal 2)
```bash
cd frontend
npm install
# create .env and set VITE_API_BASE=http://127.0.0.1:5000
npm run dev -- --host 0.0.0.0
```
Open the URL printed by Vite. On a phone, camera access requires HTTPS; `localhost` on the same phone is treated differently from a laptop's LAN address. For remote phone access deploy the frontend and backend.

## Deploy for phone access
1. Push the extracted project contents to a GitHub repository (do not upload the ZIP as a single file).
2. On Render, create a Web Service from the repo using `render.yaml` (or set root directory `backend`, build `pip install -r requirements.txt`, start `gunicorn app:app --bind 0.0.0.0:$PORT --workers 1 --timeout 120`).
3. Copy the Render service URL.
4. On Vercel, import the same repo, set Root Directory to `frontend`, Framework preset Vite, Build `npm run build`, Output `dist`, and environment variable `VITE_API_BASE` to the Render URL.
5. In Render environment variables set `CORS_ORIGINS` to the exact Vercel domain. Redeploy backend and frontend.
6. Open the Vercel HTTPS URL on Android Chrome and allow camera permission.

Free hosting may sleep and SQLite/local files on ephemeral hosting may reset. Use persistent storage or managed database for durable production data. Render disk persistence may require a paid persistent disk. Do not store sensitive camera recordings without informed consent.

## Collect and train a starter model
1. Deploy backend with MediaPipe dependencies working.
2. Open Sign to Text, start camera, choose a label, and collect multiple varied samples for that correctly verified sign.
3. Collect at least 10 samples per label for the script's minimum; aim for 30–50+ per label across varied users, angles, lighting and backgrounds. Keep a separate test set from people/sessions not used for collection.
4. On a computer with the source and backend dependencies installed, run `python backend/train_static_model.py`.
5. Place the generated `backend/models/static_sign_model.joblib` in the backend deployment and redeploy. Do not commit personal raw recordings. The training samples file is local data and should be handled carefully.
6. Evaluate accuracy, confusion matrix, false predictions and performance on unseen signers before presenting it as recognition.

This starter trainer uses a static single-hand pose vector. It is not suitable for signs whose meaning depends on movement, both hands, body posture or facial expression; those require a temporal multimodal dataset/model.

## API
- `GET /api/health`
- `GET /api/vocabulary`
- `POST /api/detect` `{ "image": "data:image/jpeg;base64,..." }`
- `POST /api/collect` `{ "label": "HELLO", "landmarks": [63 numbers] }`
- `GET /api/sample-counts`
- `POST /api/translate` `{ "text": "hello water" }`
- `GET/POST /api/conversations`
- `GET/POST /api/corrections`

## Privacy and safety
Camera frames are sent to the configured backend for processing and are not saved by `/api/detect`. Only explicit sample collection writes landmark vectors to `backend/data/isl_samples.jsonl`. Use consent-based, non-identifying sample collection. Configure CORS to the deployed frontend origin rather than `*` for public deployment.
