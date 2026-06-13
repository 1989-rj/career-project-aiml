import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import GradientBoostingClassifier, GradientBoostingRegressor, RandomForestClassifier
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import (classification_report, roc_auc_score,
                             mean_absolute_error, r2_score, confusion_matrix)
import pickle, json, warnings
warnings.filterwarnings('ignore')

print("="*60)
print("PLACEMENT RISK MODEL TRAINING PIPELINE")
print("="*60)

df = pd.read_csv('placement_risk_dataset.csv')

# ─── FEATURE ENGINEERING ────────────────────────────────────────────
cat_cols = ['course','region','sector','institute_tier']
le_dict  = {}
df_enc   = df.copy()
for col in cat_cols:
    le = LabelEncoder()
    df_enc[col] = le.fit_transform(df[col])
    le_dict[col] = le

FEATURES = [
    'course','year_of_graduation','region','sector',
    'cgpa','internship_count','certifications','projects',
    'aptitude_score','soft_skill_rating',
    'institute_tier','placement_rate_hist','recruiter_count',
    'cell_activity_score','salary_benchmark',
    'job_demand','region_job_density','sector_trend','macro_index',
    'applications_sent','interviews_attended','resume_updates',
    'portal_activity_score','employability_score'
]

X = df_enc[FEATURES]
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# ─── MODEL 1: PLACED_3M ─────────────────────────────────────────────
print("\n[1/4] Training: Placement within 3 months classifier")
y3 = df_enc['placed_3m']
X_tr,X_te,y_tr,y_te = train_test_split(X_scaled,y3,test_size=0.2,random_state=42,stratify=y3)
m3 = GradientBoostingClassifier(n_estimators=200,learning_rate=0.05,max_depth=4,random_state=42)
m3.fit(X_tr, y_tr)
auc3 = roc_auc_score(y_te, m3.predict_proba(X_te)[:,1])
print(f"   AUC-ROC: {auc3:.4f}")
print(f"   {classification_report(y_te, m3.predict(X_te), target_names=['Not placed','Placed 3m'], zero_division=0)}")

# ─── MODEL 2: PLACED_6M ─────────────────────────────────────────────
print("[2/4] Training: Placement within 6 months classifier")
y6 = df_enc['placed_6m']
X_tr,X_te,y_tr,y_te = train_test_split(X_scaled,y6,test_size=0.2,random_state=42,stratify=y6)
m6 = GradientBoostingClassifier(n_estimators=200,learning_rate=0.05,max_depth=4,random_state=42)
m6.fit(X_tr, y_tr)
auc6 = roc_auc_score(y_te, m6.predict_proba(X_te)[:,1])
print(f"   AUC-ROC: {auc6:.4f}")
print(f"   {classification_report(y_te, m6.predict(X_te), target_names=['Not placed','Placed 6m'], zero_division=0)}")

# ─── MODEL 3: PLACED_12M ─────────────────────────────────────────────
print("[3/4] Training: Placement within 12 months classifier")
y12 = df_enc['placed_12m']
X_tr,X_te,y_tr,y_te = train_test_split(X_scaled,y12,test_size=0.2,random_state=42,stratify=y12)
m12 = GradientBoostingClassifier(n_estimators=200,learning_rate=0.05,max_depth=4,random_state=42)
m12.fit(X_tr, y_tr)
auc12 = roc_auc_score(y_te, m12.predict_proba(X_te)[:,1])
print(f"   AUC-ROC: {auc12:.4f}")

# ─── MODEL 4: SALARY REGRESSION ──────────────────────────────────────
print("[4/4] Training: Salary regression (placed students only)")
df_placed = df_enc[df_enc['salary'] > 0].copy()
Xs = df_placed[FEATURES]
Xs_sc = scaler.transform(Xs)
ys = np.log1p(df_placed['salary'])
Xtr,Xte,ytr,yte = train_test_split(Xs_sc,ys,test_size=0.2,random_state=42)
msal = GradientBoostingRegressor(n_estimators=200,learning_rate=0.05,max_depth=4,random_state=42)
msal.fit(Xtr, ytr)
pred_sal = np.expm1(msal.predict(Xte))
act_sal  = np.expm1(yte)
mae  = mean_absolute_error(act_sal, pred_sal)
r2   = r2_score(act_sal, pred_sal)
print(f"   MAE: INR {mae:,.0f}  |  R^2: {r2:.4f}")

# --- FEATURE IMPORTANCE ----------------------------------------------
fi_df = pd.DataFrame({
    'feature': FEATURES,
    'importance_3m':  m3.feature_importances_,
    'importance_6m':  m6.feature_importances_,
    'importance_12m': m12.feature_importances_,
    'importance_sal': msal.feature_importances_,
}).sort_values('importance_6m', ascending=False)
fi_df.to_csv('feature_importance.csv', index=False)
print("\nTop 10 features (placement 6m):")
print(fi_df[['feature','importance_6m']].head(10).to_string(index=False))

# ─── SAVE MODELS ─────────────────────────────────────────────────────
with open('models.pkl','wb') as f:
    pickle.dump({'m3':m3,'m6':m6,'m12':m12,'msal':msal,
                 'scaler':scaler,'le_dict':le_dict,'features':FEATURES}, f)

metrics = {
    'placed_3m_auc':  round(auc3,4),
    'placed_6m_auc':  round(auc6,4),
    'placed_12m_auc': round(auc12,4),
    'salary_mae':     round(mae,0),
    'salary_r2':      round(r2,4)
}
with open('model_metrics.json','w') as f:
    json.dump(metrics, f, indent=2)

print("\n[OK] All 4 models trained and saved to models.pkl")
print(json.dumps(metrics, indent=2))
