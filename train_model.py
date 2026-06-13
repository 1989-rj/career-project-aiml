import pandas as pd
import numpy as np
import os
import pickle
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import accuracy_score, roc_auc_score, mean_absolute_error, r2_score
from xgboost import XGBClassifier, XGBRegressor

print("="*60)
print("TRAINING COMPREHENSIVE PLACEMENT RISK & SALARY MODELS (XGBOOST)")
print("="*60)

# 1. Load dataset
DATA_PATH = "placement_risk_dataset.csv"
df = pd.read_csv(DATA_PATH)

# Clean dataset
df = df.dropna()

# 2. Encode categorical variables
cat_cols = ['course', 'region', 'sector', 'institute_tier']
le_dict = {}
df_enc = df.copy()

for col in cat_cols:
    le = LabelEncoder()
    df_enc[col] = le.fit_transform(df[col])
    le_dict[col] = le

FEATURES = [
    'course', 'year_of_graduation', 'region', 'sector',
    'cgpa', 'internship_count', 'certifications', 'projects',
    'aptitude_score', 'soft_skill_rating',
    'institute_tier', 'placement_rate_hist', 'recruiter_count',
    'cell_activity_score', 'salary_benchmark',
    'job_demand', 'region_job_density', 'sector_trend', 'macro_index',
    'applications_sent', 'interviews_attended', 'resume_updates',
    'portal_activity_score', 'employability_score'
]

X = df_enc[FEATURES]
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# 3. Train Classifier Models (3m, 6m, 12m)
models = {}
targets = {
    'placed_3m': 'placement_model_3m.pkl',
    'placed_6m': 'placement_model_6m.pkl',
    'placed_12m': 'placement_model_12m.pkl'
}

for target, filename in targets.items():
    print(f"\nTraining Classifier for {target}...")
    y = df_enc[target]
    
    X_train, X_test, y_train, y_test = train_test_split(
        X_scaled, y, test_size=0.2, random_state=42, stratify=y
    )
    
    clf = XGBClassifier(
        n_estimators=150,
        learning_rate=0.08,
        max_depth=5,
        random_state=42,
        eval_metric='logloss'
    )
    clf.fit(X_train, y_train)
    
    acc = accuracy_score(y_test, clf.predict(X_test))
    auc = roc_auc_score(y_test, clf.predict_proba(X_test)[:, 1])
    print(f"      Accuracy: {acc:.4f}")
    print(f"      AUC-ROC:  {auc:.4f}")
    
    # Save model
    with open(f"models/{filename}", "wb") as f:
        pickle.dump(clf, f)

# 4. Train Salary Regressor Model (placed students only)
print("\nTraining Salary Regressor (placed only)...")
df_placed = df_enc[df_enc['salary'] > 0].copy()
X_placed = df_placed[FEATURES]
y_placed = np.log1p(df_placed['salary']) # log transform to normalize starting salaries

X_train_r, X_test_r, y_train_r, y_test_r = train_test_split(
    X_placed, y_placed, test_size=0.2, random_state=42
)

X_train_r_scaled = scaler.transform(X_train_r)
X_test_r_scaled = scaler.transform(X_test_r)

reg = XGBRegressor(
    n_estimators=150,
    learning_rate=0.08,
    max_depth=5,
    random_state=42
)
reg.fit(X_train_r_scaled, y_train_r)

# Evaluate Regressor
y_pred_r = np.expm1(reg.predict(X_test_r_scaled))
y_test_r_orig = np.expm1(y_test_r)
mae = mean_absolute_error(y_test_r_orig, y_pred_r)
r2 = r2_score(y_test_r_orig, y_pred_r)
print(f"      MAE: INR {mae:,.0f}")
print(f"      R^2: {r2:.4f}")

# Save Salary model, Scaler, and Label Encoders
with open("models/salary_model.pkl", "wb") as f:
    pickle.dump(reg, f)

with open("models/scaler.pkl", "wb") as f:
    pickle.dump(scaler, f)

with open("models/le_dict.pkl", "wb") as f:
    pickle.dump(le_dict, f)

print("\n[OK] All comprehensive models trained and saved to models/ directory successfully!")
