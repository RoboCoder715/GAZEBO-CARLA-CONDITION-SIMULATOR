# Simulation Validation Dashboard

**Group Members:** Anshul Kataria | Yuvraj Sehgal | Anant Bedi  
**Dataset:** CARLA / Gazebo Simulator  
**Model:** Linear Regression (R² = 0.9598)

---

## Project Structure

```
render_app/
├── app.py               # Flask application + prediction API
├── model.pkl            # Trained Linear Regression model
├── requirements.txt     # Python dependencies
├── render.yaml          # Render deployment config
└── templates/
    └── index.html       # Dashboard UI
```

---

## How to Deploy on Render

### Step 1 — Push to GitHub

1. Create a new repository on [github.com](https://github.com)
2. Upload all files from this folder to the repository root
3. Make sure `model.pkl` is included (it is the trained model)

### Step 2 — Create a Render Web Service

1. Go to [render.com](https://render.com) and sign up / log in
2. Click **New** → **Web Service**
3. Connect your GitHub account and select the repository you just created
4. Fill in the settings:
   - **Name:** simulation-validation-dashboard (or any name)
   - **Environment:** Python
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app --bind 0.0.0.0:$PORT --workers 2`
5. Click **Create Web Service**
6. Wait 2-3 minutes for the build to finish
7. Your dashboard will be live at the URL Render provides (e.g. `https://simulation-validation-dashboard.onrender.com`)

> Render's free tier will spin down after 15 minutes of inactivity.
> The first request after spin-down takes ~30 seconds to load — this is normal.

---

## How to Run Locally (for testing before deploying)

```bash
# Install dependencies
pip install -r requirements.txt

# Run the app
python app.py
```

Then open http://localhost:5000 in your browser.

---

## API Endpoints

| Endpoint         | Method | Description                          |
|------------------|--------|--------------------------------------|
| `/`              | GET    | Dashboard UI                         |
| `/predict`       | POST   | Run speed prediction (JSON body)     |
| `/rmse_data`     | GET    | RMSE and degradation data for charts |
| `/health`        | GET    | Health check                         |

### Example prediction request

```bash
curl -X POST https://your-app.onrender.com/predict \
  -H "Content-Type: application/json" \
  -d '{"gt_speed": 20, "gt_steering": 5, "condition": "Snow", "simulator": "CARLA"}'
```

### Example response

```json
{
  "predicted_speed": 22.47,
  "speed_error": 2.47,
  "rmse": 3.0,
  "degradation_pct": 500.0,
  "confidence_lower": 19.47,
  "confidence_upper": 25.47,
  "condition": "Snow",
  "simulator": "CARLA"
}
```
