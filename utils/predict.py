import pickle
import os
import numpy as np
import pandas as pd
import shap

MODELS_DIR = "models"
m3_model = None
m6_model = None
m12_model = None
sal_model = None
scaler_obj = None
le_dict = None
shap_explainer = None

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

FEATURE_LABELS = {
    'cgpa': 'Low CGPA',
    'internship_count': 'No or low internship exposure',
    'certifications': 'Low technical certifications count',
    'projects': 'Limited practical projects on resume',
    'aptitude_score': 'Weak aptitude evaluation score',
    'soft_skill_rating': 'Weak communication rating',
    'institute_tier': 'Weak college placement network',
    'applications_sent': 'Inactive job portal engagement',
    'interviews_attended': 'Low interview conversion progress',
    'resume_updates': 'Infrequent resume revisions',
    'portal_activity_score': 'Low activity on job boards',
    'job_demand': 'Weak field-wise hiring demand',
    'region_job_density': 'Low job density in search region',
    'sector_trend': 'Sluggish hiring trends in target sector'
}

SECTOR_MAP = {
    'B.Tech CS':'IT','B.Tech IT':'IT','MCA':'IT','M.Tech CS':'IT','BCA':'IT','B.Sc CS':'IT',
    'B.Tech ECE':'Electronics','B.Tech Mech':'Manufacturing','B.Tech Civil':'Infrastructure',
    'MBA':'BFSI','MBA Finance':'BFSI','MBA HR':'BFSI','B.Com':'BFSI',
    'B.Pharm':'Pharma','Nursing':'Healthcare'
}

def load_models():
    global m3_model, m6_model, m12_model, sal_model, scaler_obj, le_dict, shap_explainer
    if m3_model is None:
        m3_path = os.path.join(MODELS_DIR, "placement_model_3m.pkl")
        m6_path = os.path.join(MODELS_DIR, "placement_model_6m.pkl")
        m12_path = os.path.join(MODELS_DIR, "placement_model_12m.pkl")
        sal_path = os.path.join(MODELS_DIR, "salary_model.pkl")
        scaler_path = os.path.join(MODELS_DIR, "scaler.pkl")
        le_path = os.path.join(MODELS_DIR, "le_dict.pkl")

        if not (os.path.exists(m3_path) and os.path.exists(m6_path) and os.path.exists(m12_path) and 
                os.path.exists(sal_path) and os.path.exists(scaler_path) and os.path.exists(le_path)):
            raise FileNotFoundError("Comprehensive model PKLs not found. Please train models first.")

        with open(m3_path, "rb") as f:
            m3_model = pickle.load(f)
        with open(m6_path, "rb") as f:
            m6_model = pickle.load(f)
        with open(m12_path, "rb") as f:
            m12_model = pickle.load(f)
        with open(sal_path, "rb") as f:
            sal_model = pickle.load(f)
        with open(scaler_path, "rb") as f:
            scaler_obj = pickle.load(f)
        with open(le_path, "rb") as f:
            le_dict = pickle.load(f)

        # Initialize SHAP explainer on 6-month model (main model representing core timeline)
        shap_explainer = shap.TreeExplainer(m6_model)

def predict_placement_risk(student_data):
    load_models()

    # 1. Capture 14 student inputs
    course = student_data['course']
    year = int(student_data.get('year_of_graduation', student_data.get('year', 2026)))
    region = student_data.get('region', 'Bangalore')
    sector = SECTOR_MAP.get(course, 'General')
    
    cgpa = float(student_data['cgpa'])
    intern = int(student_data.get('internship_count', student_data.get('internships_count', 0)))
    certs = int(student_data.get('certifications', student_data.get('certifications_count', 0)))
    projs = int(student_data.get('projects', student_data.get('projects_count', 0)))
    apt = float(student_data.get('aptitude_score', 65.0))
    soft = float(student_data.get('soft_skill_rating', student_data.get('communication_score', 3.5)))

    tier = student_data['institute_tier']
    apps = int(student_data.get('applications_sent', 10))
    ivs = int(student_data.get('interviews_attended', 2))
    resup = int(student_data.get('resume_updates', 1))
    portal = float(student_data.get('portal_activity_score', 0.40))

    # 2. Derive 10 college / market indicators
    tier_stats = {
        'Tier 1': {'pr': 0.88, 'rc': 180, 'ca': 0.82, 'sb': 900000},
        'Tier 2': {'pr': 0.68, 'rc': 80,  'ca': 0.62, 'sb': 600000},
        'Tier 3': {'pr': 0.42, 'rc': 30,  'ca': 0.38, 'sb': 380000},
    }
    t = tier_stats.get(tier, tier_stats['Tier 3'])

    sector_demand = {
        'IT': 0.85, 'Electronics': 0.72, 'Manufacturing': 0.58,
        'Infrastructure': 0.45, 'BFSI': 0.65, 'Pharma': 0.60,
        'Healthcare': 0.70, 'General': 0.50
    }
    region_density = {
        'Mumbai': 0.85, 'Bangalore': 0.92, 'Delhi': 0.83, 'Hyderabad': 0.87,
        'Pune': 0.82, 'Chennai': 0.80, 'Kolkata': 0.68, 'Ahmedabad': 0.72,
        'Jaipur': 0.60, 'Lucknow': 0.55, 'Bhopal': 0.52, 'Patna': 0.48
    }
    sector_trend_map = {
        'IT': 0.85, 'Electronics': 0.68, 'Manufacturing': 0.55,
        'Infrastructure': 0.48, 'BFSI': 0.72, 'Pharma': 0.60,
        'Healthcare': 0.70, 'General': 0.50
    }

    job_demand = sector_demand.get(sector, 0.60)
    reg_density = region_density.get(region, 0.65)
    sec_trend = sector_trend_map.get(sector, 0.60)
    macro = 0.65

    # Employability Composite Score formula
    emp_score = (
        cgpa / 10 * 0.30 +
        min(intern / 3, 1.0) * 0.20 +
        t['pr'] * 0.15 +
        job_demand * 0.15 +
        reg_density * 0.10 +
        t['ca'] * 0.05 +
        apt / 100 * 0.05
    )

    # Encode categorical fields
    row = {
        'course':               le_dict['course'].transform([course])[0],
        'year_of_graduation':   year,
        'region':               le_dict['region'].transform([region])[0],
        'sector':               le_dict['sector'].transform([sector])[0],
        'cgpa':                 cgpa,
        'internship_count':     intern,
        'certifications':       certs,
        'projects':             projs,
        'aptitude_score':       apt,
        'soft_skill_rating':    soft,
        'institute_tier':       le_dict['institute_tier'].transform([tier])[0],
        'placement_rate_hist':  t['pr'],
        'recruiter_count':      t['rc'],
        'cell_activity_score':  t['ca'],
        'salary_benchmark':     t['sb'],
        'job_demand':           job_demand,
        'region_job_density':   reg_density,
        'sector_trend':         sec_trend,
        'macro_index':          macro,
        'applications_sent':    apps,
        'interviews_attended':  ivs,
        'resume_updates':       resup,
        'portal_activity_score': portal,
        'employability_score':  round(emp_score, 4)
    }

    df_row = pd.DataFrame([row])[FEATURES]
    scaled_row = scaler_obj.transform(df_row)

    # 3. Model Predictions (3m, 6m, 12m)
    prob_3m = float(m3_model.predict_proba(scaled_row)[0][1])
    prob_6m = float(m6_model.predict_proba(scaled_row)[0][1])
    prob_12m = float(m12_model.predict_proba(scaled_row)[0][1])

    # expected salary LPA
    if prob_12m > 0.1:
        sal_pred = float(np.expm1(sal_model.predict(scaled_row)[0]))
        salary_low = int(sal_pred * 0.85)
        salary_high = int(sal_pred * 1.15)
        # Convert to LPA unit for prediction range display
        predicted_salary_lpa = round(sal_pred / 100000, 2)
    else:
        salary_low, salary_high = 0, 0
        predicted_salary_lpa = 0.0

    # 4. Placement Risk Scoring
    # risk_score = 1 - prob_placed_6m
    risk_score = round(1.0 - prob_6m, 4)
    
    if risk_score <= 0.30:
        risk_level = "Low"
    elif risk_score <= 0.60:
        risk_level = "Medium"
    else:
        risk_level = "High"

    # 5. SHAP Explainable AI Reasons
    shap_vals = shap_explainer.shap_values(scaled_row)
    if isinstance(shap_vals, list):
        shap_vals_sample = shap_vals[1][0]
    elif len(shap_vals.shape) == 3:
        shap_vals_sample = shap_vals[0, :, 1]
    else:
        shap_vals_sample = shap_vals[0]

    # Find top negative contributions (SHAP value < 0)
    sorted_indices = np.argsort(shap_vals_sample)
    reasons = []
    for idx in sorted_indices:
        feat_name = FEATURES[idx]
        val = shap_vals_sample[idx]
        if val < 0:
            label = FEATURE_LABELS.get(feat_name, None)
            if label and label not in reasons:
                reasons.append(label)
                
    if not reasons:
        reasons.append("Overall competitive profile markers")

    # Limit to top 3 reasons
    reasons = reasons[:3]

    return {
        'prob_placed_3m': round(prob_3m, 4),
        'prob_placed_6m': round(prob_6m, 4),
        'prob_placed_12m': round(prob_12m, 4),
        'predicted_salary_lpa': predicted_salary_lpa,
        'salary_low': salary_low,
        'salary_high': salary_high,
        'risk_score': risk_score,
        'risk_level': risk_level,
        'shap_reasons': reasons,
        'employability_score': round(emp_score, 4)
    }
