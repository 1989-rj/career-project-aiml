from utils.pdf_generator import generate_pdf
import os

student = {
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
}

prediction = {
    "prob_placed_3m": 4.43,
    "prob_placed_6m": 36.84,
    "prob_placed_12m": 99.16,
    "salary_low": 887333,
    "salary_high": 1200509,
    "risk_score": 0.6316,
    "risk_level": "High",
    "shap_reasons": ["Inactive job portal engagement", "Infrequent resume revisions", "No or low internship exposure"]
}

report_text = """### 1. Placement Risk Summary
This is a summary.

### 2. Main Reasons Behind the Risk
- Reason 1
- Reason 2

### 3. Salary Expectation Explanation
Salary explanation.
"""

try:
    generate_pdf(student, prediction, report_text, "test_report.pdf")
    print("PDF generated successfully:", os.path.exists("test_report.pdf"))
    if os.path.exists("test_report.pdf"):
        os.remove("test_report.pdf") # clean up
except Exception as e:
    print("PDF generation error:", e)
