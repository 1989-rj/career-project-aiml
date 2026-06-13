import urllib.request
import json

data = {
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

req = urllib.request.Request(
    'http://localhost:5050/predict',
    data=json.dumps(data).encode('utf-8'),
    headers={'Content-Type': 'application/json'}
)

try:
    with urllib.request.urlopen(req) as response:
        res_text = response.read().decode('utf-8')
        print("--- API Prediction Response ---")
        print(json.dumps(json.loads(res_text), indent=2))
except Exception as e:
    print("Error:", e)
    if hasattr(e, 'read'):
        print(e.read().decode())
