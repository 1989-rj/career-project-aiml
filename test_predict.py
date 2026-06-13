import urllib.request
import json

data = {
    "course": "B.Tech CS",
    "year_of_graduation": 2026,
    "region": "Bangalore",
    "cgpa": 7.8,
    "internship_count": 1,
    "institute_tier": "Tier 2"
}

req = urllib.request.Request(
    'http://localhost:5050/predict',
    data=json.dumps(data).encode('utf-8'),
    headers={'Content-Type': 'application/json'}
)

try:
    with urllib.request.urlopen(req) as response:
        html = response.read()
        print(json.dumps(json.loads(html.decode('utf-8')), indent=2))
except Exception as e:
    print("Error:", e)
    if hasattr(e, 'read'):
        print(e.read().decode())
