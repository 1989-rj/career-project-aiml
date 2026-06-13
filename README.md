# Career Success — Placement Risk Prediction System
**AI-powered placement risk modeling for education loan borrowers**
Built for: Problem Statement 1 — Linking StudyAbroad Education Loan to Career Success

---

## What's Included

| File | Description |
|------|-------------|
| `placement_risk_dataset.csv` | 10,000-row synthetic dataset — all 33 columns |
| `models.pkl` | 4 trained ML models (serialized) |
| `train_models.py` | Full training pipeline — run to retrain |
| `generate_dataset.py` | Dataset generator — run to regenerate or scale up |
| `app.py` | Flask REST API — production-ready prediction endpoint |
| `feature_importance.csv` | Feature importance scores for all 4 models |
| `model_metrics.json` | Evaluation metrics |

---

## Dataset Schema — All 33 Columns

### Student Academic
| Column | Type | Description |
|--------|------|-------------|
| student_id | string | Unique ID (S00001..S10000) |
| course | categorical | 15 course types |
| year_of_graduation | int | 2022–2025 |
| region | categorical | 12 Indian cities |
| sector | categorical | IT / BFSI / Healthcare / etc. |
| cgpa | float | 4.0–10.0 |
| internship_count | int | 0–4 |
| certifications | int | 0–5 |
| projects | int | 0–5 |
| aptitude_score | float | 20–100 |
| soft_skill_rating | float | 1.0–5.0 |

### Institute Level
| Column | Type | Description |
|--------|------|-------------|
| institute_tier | categorical | Tier 1 / Tier 2 / Tier 3 |
| placement_rate_hist | float | Historic placement rate 0–1 |
| recruiter_count | int | Companies visiting campus |
| cell_activity_score | float | Placement cell activity 0–1 |
| salary_benchmark | int | Institute median salary (INR) |

### Labor Market
| Column | Type | Description |
|--------|------|-------------|
| job_demand | float | Field-wise job demand 0–1 |
| region_job_density | float | Regional job availability 0–1 |
| sector_trend | float | Sector hiring trend 0–1 |
| macro_index | float | Macro hiring sentiment 0–1 |

### Real-Time Activity
| Column | Type | Description |
|--------|------|-------------|
| applications_sent | int | Job applications submitted |
| interviews_attended | int | Interview rounds attended |
| resume_updates | int | Resume revision count |
| portal_activity_score | float | Job portal engagement 0–1 |

### Derived / Composite
| Column | Type | Description |
|--------|------|-------------|
| employability_score | float | Composite score 0–1 |

### Outcome Labels (Targets)
| Column | Type | Description |
|--------|------|-------------|
| months_to_placement | int | Actual months to first job |
| placed_3m | binary | Placed within 3 months |
| placed_6m | binary | Placed within 6 months |
| placed_12m | binary | Placed within 12 months |
| salary | int | Starting salary in INR (0 if not placed) |
| risk_score | float | Numerical risk 0–1 |
| risk | categorical | Low / Medium / High |
| ai_risk_summary | string | Human-readable risk explanation |

---

## Model Performance

| Model | Metric | Score |
|-------|--------|-------|
| Placed within 3m | AUC-ROC | 0.9287 |
| Placed within 6m | AUC-ROC | 0.8691 |
| Placed within 12m | AUC-ROC | 1.0000 |
| Salary regression | R² | 0.9294 |
| Salary regression | MAE | ₹73,496 |

---

## Getting Started

Follow these steps to set up the project locally on your machine.

### Prerequisites
- Python 3.8 or higher installed.

### 1. Clone & Set Up Environment
```bash
# Clone the repository (replace with your actual git URL)
git clone https://github.com/your-username/career-project-aiml.git
cd career-project-aiml

# Create a virtual environment
python -m venv venv

# Activate the virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables
Copy the `.env.example` file to create a local `.env` configuration:
```bash
cp .env.example .env
```
Open `.env` and fill in your custom values:
- `SECRET_KEY`: Used by Flask to secure sessions (optional, defaults to a safe built-in value).
- `GEMINI_API_KEY`: Provide your Gemini API key to enable live Generative AI reports. If not provided, the application will automatically fall back to high-fidelity offline test reports.

### 4. Initialize the Database
Before running the server, initialize the SQLite database to seed default user accounts (`student1` and `lender1` with password `password123`):
```bash
python init_db.py
```

### 5. Start the Web Server
Launch the Flask backend server:
```bash
python app.py
# Runs locally on http://localhost:5050
```

---

## API & Usage

### Live Endpoint Check (GET `/health`)
```bash
curl http://localhost:5050/health
```

### Predict Risk & Salary (POST `/predict`)
Send a POST request containing student academic and behavioral indicators:
```bash
curl -X POST http://localhost:5050/predict \
  -H "Content-Type: application/json" \
  -d '{
    "course": "B.Tech CS",
    "year_of_graduation": 2026,
    "region": "Bangalore",
    "cgpa": 7.8,
    "internship_count": 1,
    "certifications": 2,
    "projects": 3,
    "aptitude_score": 72,
    "soft_skill_rating": 3.8,
    "institute_tier": "Tier 2",
    "applications_sent": 15,
    "interviews_attended": 3,
    "resume_updates": 2,
    "portal_activity_score": 0.60
  }'
```

#### Sample API Response
```json
{
  "prob_placed_3m": 4.43,
  "prob_placed_6m": 36.84,
  "prob_placed_12m": 99.16,
  "predicted_salary_lpa": 10.44,
  "salary_low": 887333,
  "salary_high": 1200509,
  "risk_score": 63.16,
  "risk_level": "High",
  "shap_reasons": [
    "Inactive job portal engagement",
    "Infrequent resume revisions",
    "No or low internship exposure"
  ]
}
```

---

## Training & Scaling Models

### Retrain Models
You can retrain the machine learning models at any time.

* **XGBoost Pipeline** (re-trains individual XGBoost classifier models and the salary regressor used by default in the web app):
  ```bash
  python train_model.py
  ```
  Saves outputs directly to `models/`.

* **Scikit-Learn Pipeline** (alternative Gradient Boosting training pipeline):
  ```bash
  python train_models.py
  ```
  Saves outputs to `models.pkl` and `model_metrics.json`.

### Scale Up the Dataset
To regenerate or scale up the synthetic dataset:
1. Open `generate_dataset.py`.
2. Change the row count variable `N = 10000` to a larger value (e.g., `100000`).
3. Run the generator script:
   ```bash
   python generate_dataset.py
   ```

---

## Gap-Filling Strategy

| Gap | Strategy Used |
|-----|--------------|
| Placement timing (3m/6m/12m) | Derived from employability_score using probabilistic model |
| Institute trends | Tier-based distributions (Tier 1: 85–95% placement rate) |
| Labor market demand | Course × region × sector composite scores |
| Real-time activity | Correlated simulation with placement outcome |
