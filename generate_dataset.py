import pandas as pd
import numpy as np
from faker import Faker
import warnings
warnings.filterwarnings('ignore')

fake = Faker('en_IN')
np.random.seed(42)
N = 10000

# ─── 1. STUDENT ACADEMIC ────────────────────────────────────────────
courses = {
    'B.Tech CS':    {'demand': 0.85, 'salary_base': 700000,  'tier_boost': 1.3},
    'B.Tech IT':    {'demand': 0.80, 'salary_base': 650000,  'tier_boost': 1.25},
    'B.Tech ECE':   {'demand': 0.72, 'salary_base': 600000,  'tier_boost': 1.2},
    'B.Tech Mech':  {'demand': 0.58, 'salary_base': 500000,  'tier_boost': 1.1},
    'B.Tech Civil': {'demand': 0.45, 'salary_base': 420000,  'tier_boost': 1.0},
    'MBA':          {'demand': 0.62, 'salary_base': 750000,  'tier_boost': 1.4},
    'MBA Finance':  {'demand': 0.65, 'salary_base': 800000,  'tier_boost': 1.4},
    'MBA HR':       {'demand': 0.50, 'salary_base': 600000,  'tier_boost': 1.2},
    'MCA':          {'demand': 0.75, 'salary_base': 580000,  'tier_boost': 1.2},
    'M.Tech CS':    {'demand': 0.82, 'salary_base': 900000,  'tier_boost': 1.35},
    'BCA':          {'demand': 0.60, 'salary_base': 380000,  'tier_boost': 1.1},
    'B.Sc CS':      {'demand': 0.58, 'salary_base': 350000,  'tier_boost': 1.05},
    'B.Pharm':      {'demand': 0.55, 'salary_base': 400000,  'tier_boost': 1.0},
    'Nursing':      {'demand': 0.70, 'salary_base': 350000,  'tier_boost': 1.0},
    'B.Com':        {'demand': 0.48, 'salary_base': 380000,  'tier_boost': 1.1},
}
course_names = list(courses.keys())
course_weights = [0.18,0.10,0.10,0.10,0.05,0.08,0.05,0.04,0.06,0.04,0.05,0.04,0.04,0.04,0.03]

tiers = ['Tier 1', 'Tier 2', 'Tier 3']
tier_weights = [0.20, 0.45, 0.35]

regions = ['Mumbai', 'Bangalore', 'Delhi', 'Hyderabad', 'Pune', 'Chennai',
           'Kolkata', 'Ahmedabad', 'Jaipur', 'Lucknow', 'Bhopal', 'Patna']
region_demand = {
    'Mumbai':0.85,'Bangalore':0.92,'Delhi':0.83,'Hyderabad':0.87,'Pune':0.82,
    'Chennai':0.80,'Kolkata':0.68,'Ahmedabad':0.72,'Jaipur':0.60,'Lucknow':0.55,
    'Bhopal':0.52,'Patna':0.48
}

# ─── 2. BUILD ROW BY ROW ────────────────────────────────────────────
rows = []
for i in range(N):
    student_id = f"S{i+1:05d}"
    course = np.random.choice(course_names, p=course_weights)
    tier   = np.random.choice(tiers, p=tier_weights)
    region = np.random.choice(regions)
    
    c = courses[course]
    
    # CGPA — higher in tier 1, lower in tier 3
    cgpa_mean = {'Tier 1': 7.8, 'Tier 2': 7.0, 'Tier 3': 6.2}[tier]
    cgpa = round(np.clip(np.random.normal(cgpa_mean, 0.8), 4.0, 10.0), 2)
    
    # Internships
    intern_probs = {'Tier 1': [0.05,0.20,0.40,0.25,0.10],
                    'Tier 2': [0.15,0.35,0.35,0.12,0.03],
                    'Tier 3': [0.35,0.40,0.20,0.04,0.01]}
    internship_count = np.random.choice([0,1,2,3,4], p=intern_probs[tier])
    
    certifications = np.random.choice([0,1,2,3,4,5],
        p=[0.20,0.30,0.25,0.15,0.07,0.03])
    
    projects = np.random.choice([0,1,2,3,4,5],
        p=[0.10,0.20,0.30,0.25,0.10,0.05])
    
    aptitude_score = round(np.clip(np.random.normal(
        65 + (cgpa - 6) * 5, 12), 20, 100), 1)
    
    soft_skill_rating = round(np.clip(np.random.normal(3.2, 0.8), 1, 5), 1)
    
    year_of_grad = np.random.choice([2022,2023,2024,2025], p=[0.15,0.25,0.35,0.25])
    
    # ─── 3. INSTITUTE LEVEL ─────────────────────────────────────────
    placement_rate_hist = {
        'Tier 1': round(np.clip(np.random.normal(0.88, 0.05), 0.70, 0.98), 3),
        'Tier 2': round(np.clip(np.random.normal(0.68, 0.08), 0.45, 0.85), 3),
        'Tier 3': round(np.clip(np.random.normal(0.42, 0.10), 0.15, 0.65), 3),
    }[tier]
    
    recruiter_count = int(np.clip(np.random.normal(
        {'Tier 1':180,'Tier 2':80,'Tier 3':30}[tier],
        {'Tier 1':30, 'Tier 2':20,'Tier 3':12}[tier]), 5, 300))
    
    cell_activity_score = round(np.clip(np.random.normal(
        {'Tier 1':0.82,'Tier 2':0.62,'Tier 3':0.38}[tier], 0.10), 0.10, 1.0), 3)
    
    salary_benchmark = int({'Tier 1':900000,'Tier 2':600000,'Tier 3':380000}[tier]
        * np.random.uniform(0.85, 1.15))
    
    # ─── 4. LABOR MARKET ────────────────────────────────────────────
    base_demand = c['demand']
    region_d    = region_demand[region]
    year_factor = {2022:0.88, 2023:0.92, 2024:1.0, 2025:1.05}[year_of_grad]
    
    job_demand = round(np.clip(
        base_demand * year_factor + np.random.normal(0, 0.05), 0.10, 1.0), 3)
    
    region_job_density = round(np.clip(
        region_d + np.random.normal(0, 0.04), 0.20, 1.0), 3)
    
    sector_map = {
        'B.Tech CS':'IT','B.Tech IT':'IT','MCA':'IT','M.Tech CS':'IT','BCA':'IT','B.Sc CS':'IT',
        'B.Tech ECE':'Electronics','B.Tech Mech':'Manufacturing','B.Tech Civil':'Infrastructure',
        'MBA':'BFSI','MBA Finance':'BFSI','MBA HR':'BFSI','B.Com':'BFSI',
        'B.Pharm':'Pharma','Nursing':'Healthcare'
    }
    sector = sector_map.get(course, 'General')
    
    sector_trend_map = {'IT':0.85,'Electronics':0.68,'Manufacturing':0.55,
                        'Infrastructure':0.48,'BFSI':0.72,'Pharma':0.60,
                        'Healthcare':0.70,'General':0.50}
    sector_trend = round(np.clip(
        sector_trend_map[sector] + np.random.normal(0, 0.04), 0.10, 1.0), 3)
    
    # Macro index: 0–1 composite of GDP growth, hiring sentiment
    macro_index = round(np.clip(np.random.normal(0.65, 0.12), 0.20, 1.0), 3)
    
    # ─── 5. COMPOSITE EMPLOYABILITY SCORE ───────────────────────────
    emp_score = (
        cgpa / 10 * 0.30 +
        min(internship_count / 3, 1.0) * 0.20 +
        placement_rate_hist * 0.15 +
        job_demand * 0.15 +
        region_job_density * 0.10 +
        cell_activity_score * 0.05 +
        aptitude_score / 100 * 0.05
    )
    
    # ─── 6. MONTHS TO PLACEMENT ──────────────────────────────────────
    # Lower emp_score → more months; add noise
    base_months = 18 * (1 - emp_score) + np.random.normal(0, 2)
    months_to_placement = int(np.clip(round(base_months), 1, 24))
    
    placed_3m  = 1 if months_to_placement <= 3  else 0
    placed_6m  = 1 if months_to_placement <= 6  else 0
    placed_12m = 1 if months_to_placement <= 12 else 0
    
    # ─── 7. SALARY ───────────────────────────────────────────────────
    if placed_12m:
        salary = int(
            c['salary_base'] * c['tier_boost'] *
            (0.7 + cgpa / 10 * 0.6) *
            {'Tier 1':1.3,'Tier 2':1.0,'Tier 3':0.75}[tier] *
            np.random.uniform(0.85, 1.20)
        )
        salary = max(salary, 180000)
    else:
        salary = 0  # Not placed within 12m
    
    # ─── 8. ACTIVITY SIGNALS ─────────────────────────────────────────
    # Correlated with outcome
    apps_mean = 5 + placed_12m * 20 + cgpa * 2
    applications_sent = int(np.clip(np.random.poisson(apps_mean), 0, 120))
    
    interviews_attended = int(np.clip(
        applications_sent * np.random.uniform(0.05, 0.25), 0, 30))
    
    resume_updates = int(np.clip(np.random.poisson(
        2 + placed_3m * 3 + placed_6m * 1), 0, 15))
    
    portal_activity_score = round(np.clip(
        0.2 + placed_12m * 0.4 + np.random.normal(0, 0.1), 0, 1), 3)
    
    # ─── 9. RISK LABEL ───────────────────────────────────────────────
    if months_to_placement <= 3:
        risk = 'Low'
    elif months_to_placement <= 6:
        risk = 'Low'
    elif months_to_placement <= 9:
        risk = 'Medium'
    elif months_to_placement <= 12:
        risk = 'Medium'
    else:
        risk = 'High'
    
    # ─── 10. RISK SCORE (numeric) ────────────────────────────────────
    risk_score = round(1 - emp_score, 3)
    
    # ─── 11. AI RISK REASON ──────────────────────────────────────────
    reasons = []
    if internship_count == 0: reasons.append("no internship experience")
    if cgpa < 6.0:            reasons.append("low CGPA")
    if job_demand < 0.50:     reasons.append("weak field-wise job demand")
    if tier == 'Tier 3':      reasons.append("limited institute recruiter network")
    if region_job_density < 0.55: reasons.append("low regional job density")
    if not reasons:
        if risk == 'Low':     reasons.append("strong academic + market profile")
        else:                 reasons.append("borderline employability indicators")
    ai_risk_summary = "; ".join(reasons).capitalize()
    
    rows.append({
        'student_id':           student_id,
        'course':               course,
        'year_of_graduation':   year_of_grad,
        'region':               region,
        'sector':               sector,
        'cgpa':                 cgpa,
        'internship_count':     internship_count,
        'certifications':       certifications,
        'projects':             projects,
        'aptitude_score':       aptitude_score,
        'soft_skill_rating':    soft_skill_rating,
        'institute_tier':       tier,
        'placement_rate_hist':  placement_rate_hist,
        'recruiter_count':      recruiter_count,
        'cell_activity_score':  cell_activity_score,
        'salary_benchmark':     salary_benchmark,
        'job_demand':           job_demand,
        'region_job_density':   region_job_density,
        'sector_trend':         sector_trend,
        'macro_index':          macro_index,
        'applications_sent':    applications_sent,
        'interviews_attended':  interviews_attended,
        'resume_updates':       resume_updates,
        'portal_activity_score':portal_activity_score,
        'employability_score':  round(emp_score, 4),
        'months_to_placement':  months_to_placement,
        'placed_3m':            placed_3m,
        'placed_6m':            placed_6m,
        'placed_12m':           placed_12m,
        'salary':               salary,
        'risk_score':           risk_score,
        'risk':                 risk,
        'ai_risk_summary':      ai_risk_summary,
    })

df = pd.DataFrame(rows)
df.to_csv('placement_risk_dataset.csv', index=False)
print(f"✅ Dataset generated: {len(df)} rows × {len(df.columns)} columns")
print(f"\nColumn list:\n{list(df.columns)}")
print(f"\nRisk distribution:\n{df['risk'].value_counts()}")
print(f"\nPlacement rates:\n  3m:  {df['placed_3m'].mean():.1%}\n  6m:  {df['placed_6m'].mean():.1%}\n  12m: {df['placed_12m'].mean():.1%}")
print(f"\nSalary stats (placed only):\n{df[df['salary']>0]['salary'].describe().apply(lambda x: f'{x:,.0f}')}")
