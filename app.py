"""
AI-Powered Placement Risk Modeling System for Education Loan Borrowers
Flask Backend Web Server - 24-Feature XGBoost & Gemini AI Integration
"""
from flask import Flask, request, jsonify, render_template, redirect, url_for, session, flash, send_file
import os
import json
import sqlite3
import tempfile
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv

# Load environment variables from .env file if it exists
load_dotenv()

# Import utilities
from utils.predict import predict_placement_risk, FEATURES, SECTOR_MAP
from utils.llm_report import create_career_risk_prompt, generate_ai_report, markdown_to_html
from utils.pdf_generator import generate_pdf

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'eduloan_ai_placement_risk_comprehensive_secret_key_2026')
DB_PATH = 'database.db'

COURSE_LIST = ['B.Tech CS','B.Tech IT','B.Tech ECE','B.Tech Mech','B.Tech Civil',
               'MBA','MBA Finance','MBA HR','MCA','M.Tech CS','BCA','B.Sc CS',
               'B.Pharm','Nursing','B.Com']
REGION_LIST = ['Mumbai','Bangalore','Delhi','Hyderabad','Pune','Chennai',
               'Kolkata','Ahmedabad','Jaipur','Lucknow','Bhopal','Patna']

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

# ─── AUTHENTICATION ROUTES ───────────────────────────────────────────

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']
        role = request.form['role']
        
        if not username or not password or not role:
            flash('All fields are required!', 'danger')
            return redirect(url_for('register'))
            
        hashed_pw = generate_password_hash(password)
        conn = get_db_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                (username, hashed_pw, role)
            )
            conn.commit()
            flash('Account created successfully! Log in to get started.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Username already exists. Please select another.', 'danger')
        finally:
            conn.close()
            
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        user = cursor.fetchone()
        conn.close()
        
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            flash(f"Logged in successfully. Welcome back, {username}!", "success")
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid credentials. Try again.", "danger")
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash("Successfully logged out.", "success")
    return redirect(url_for('home'))

# ─── WEBPAGE ROUTINGS ────────────────────────────────────────────────

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        flash("Please log in to access your dashboard.", "danger")
        return redirect(url_for('login'))
        
    user_id = session['user_id']
    role = session['role']
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if role == 'student':
        # Fetch student history
        cursor.execute(
            "SELECT * FROM student_profiles WHERE user_id = ? ORDER BY created_at DESC",
            (user_id,)
        )
        rows = cursor.fetchall()
        conn.close()
        
        history = [dict(r) for r in rows]
        latest_profile = history[0] if history else None
        
        # Parse next best actions list
        actions = []
        if latest_profile and latest_profile['next_best_actions']:
            actions = json.loads(latest_profile['next_best_actions'])
            
        return render_template(
            'student_dashboard.html', 
            profile=latest_profile, 
            history=history,
            actions=actions
        )
        
    elif role == 'lender':
        # Admin Dashboard: Aggregate portfolio statistics
        cursor.execute("""
            SELECT sp.*, u.username
            FROM student_profiles sp
            JOIN users u ON sp.user_id = u.id
            INNER JOIN (
                SELECT user_id, MAX(created_at) as max_date
                FROM student_profiles
                GROUP BY user_id
            ) latest ON sp.user_id = latest.user_id AND sp.created_at = latest.max_date
            ORDER BY sp.created_at DESC
        """)
        borrower_rows = cursor.fetchall()
        conn.close()
        
        borrowers = [dict(row) for row in borrower_rows]
        total_borrowers = len(borrowers)
        
        if total_borrowers > 0:
            avg_risk = (sum(b['risk_score'] for b in borrowers) / total_borrowers) * 100
            high_risk_count = sum(1 for b in borrowers if b['risk_label'] == 'High')
            
            # Average salary for placed students (salary > 0)
            salaries = [(b['salary_low'] + b['salary_high'])/2 for b in borrowers if b['salary_low'] > 0]
            avg_salary = sum(salaries) / len(salaries) if salaries else 0
            
            # Risk counts
            risk_dist = {'Low': 0, 'Medium': 0, 'High': 0}
            for b in borrowers:
                label = b['risk_label']
                risk_dist[label] = risk_dist.get(label, 0) + 1
                
            # Course-wise salaries aggregation
            course_sal_data = {}
            for b in borrowers:
                if b['salary_low'] > 0:
                    c = b['course']
                    avg_s = (b['salary_low'] + b['salary_high'])/2
                    if c not in course_sal_data:
                        course_sal_data[c] = []
                    course_sal_data[c].append(avg_s)
            
            chart_course_labels = list(course_sal_data.keys())
            chart_course_salaries = [sum(sals)/len(sals) for c, sals in course_sal_data.items()]
            courses_present = list(set(b['course'] for b in borrowers))
        else:
            avg_risk = 0.0
            high_risk_count = 0
            avg_salary = 0.0
            risk_dist = {'Low': 0, 'Medium': 0, 'High': 0}
            chart_course_labels = []
            chart_course_salaries = []
            courses_present = []
            
        stats = {
            'total_borrowers': total_borrowers,
            'avg_risk': avg_risk,
            'high_risk_count': high_risk_count,
            'avg_salary': avg_salary,
            'risk_distribution': risk_dist,
            'chart_course_labels': chart_course_labels,
            'chart_course_salaries': chart_course_salaries,
            'courses_present': courses_present,
            'borrowers': borrowers
        }
        
        # Adapt parameters so the registry table displays correctly
        for b in borrowers:
            # Table template displays: b.risk_score * 100
            # Since b.risk_score is stored as decimal fraction (0.376), we keep it as is.
            # Convert risk drivers array
            b['risk_drivers_list'] = json.loads(b['risk_drivers']) if b['risk_drivers'] else []
            b['risk_drivers'] = ", ".join(b['risk_drivers_list'])
            
        return render_template('lender_dashboard.html', stats=stats)

@app.route('/predict', methods=['GET', 'POST'])
@app.route('/profile/new', methods=['GET', 'POST'])
def predict():
    if request.method == 'GET':
        if 'user_id' not in session:
            flash("Please log in to run an assessment.", "danger")
            return redirect(url_for('login'))
        return render_template('form.html', courses=COURSE_LIST, regions=REGION_LIST)
        
    # POST execution
    is_api = request.is_json
    
    if is_api:
        data = request.get_json()
    else:
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        data = request.form.to_dict()
        
    # Verify required parameters
    required = ['course', 'region', 'cgpa', 'internship_count', 'certifications', 
                'projects', 'aptitude_score', 'soft_skill_rating', 'institute_tier', 
                'applications_sent', 'interviews_attended', 'resume_updates', 'portal_activity_score']
    
    # Handle template input naming aliases if any
    if 'internships_count' in data and 'internship_count' not in data:
        data['internship_count'] = data['internships_count']
    if 'certifications_count' in data and 'certifications' not in data:
        data['certifications'] = data['certifications_count']
    if 'projects_count' in data and 'projects' not in data:
        data['projects'] = data['projects_count']
        
    missing = [r for r in required if r not in data]
    if missing:
        return jsonify({'error': f"Missing fields: {missing}"}), 400
        
    try:
        prediction = predict_placement_risk(data)
        
        # If API query, return prediction payload immediately
        if is_api:
            return jsonify({
                'prob_placed_3m': prediction['prob_placed_3m'] * 100,
                'prob_placed_6m': prediction['prob_placed_6m'] * 100,
                'prob_placed_12m': prediction['prob_placed_12m'] * 100,
                'predicted_salary_lpa': prediction['predicted_salary_lpa'],
                'salary_low': prediction['salary_low'],
                'salary_high': prediction['salary_high'],
                'risk_score': prediction['risk_score'] * 100,
                'risk_level': prediction['risk_level'],
                'shap_reasons': prediction['shap_reasons']
            })
            
        # If form query, store details + outputs in DB and redirect
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Lookups to calculate derived parameters stored in DB
        tier = data['institute_tier']
        tier_stats = {
            'Tier 1': {'pr': 0.88, 'rc': 180, 'ca': 0.82, 'sb': 900000},
            'Tier 2': {'pr': 0.68, 'rc': 80,  'ca': 0.62, 'sb': 600000},
            'Tier 3': {'pr': 0.42, 'rc': 30,  'ca': 0.38, 'sb': 380000},
        }
        t = tier_stats.get(tier, tier_stats['Tier 3'])
        
        sector = SECTOR_MAP.get(data['course'], 'General')
        sector_demand = {'IT': 0.85, 'Electronics': 0.72, 'Manufacturing': 0.58,
                         'Infrastructure': 0.45, 'BFSI': 0.65, 'Pharma': 0.60,
                         'Healthcare': 0.70, 'General': 0.50}
        region_density = {'Mumbai': 0.85, 'Bangalore': 0.92, 'Delhi': 0.83, 'Hyderabad': 0.87,
                          'Pune': 0.82, 'Chennai': 0.80, 'Kolkata': 0.68, 'Ahmedabad': 0.72,
                          'Jaipur': 0.60, 'Lucknow': 0.55, 'Bhopal': 0.52, 'Patna': 0.48}
        sector_trend_map = {'IT': 0.85, 'Electronics': 0.68, 'Manufacturing': 0.55,
                            'Infrastructure': 0.48, 'BFSI': 0.72, 'Pharma': 0.60,
                            'Healthcare': 0.70, 'General': 0.50}
        
        job_demand = sector_demand.get(sector, 0.60)
        reg_density = region_density.get(data['region'], 0.65)
        sec_trend = sector_trend_map.get(sector, 0.60)
        
        # Compile Next Best Actions based on inputs
        actions = []
        if int(data['internship_count']) == 0:
            actions.append({"priority":"HIGH","action":"Complete 1 Professional Internship","impact":"Expands industry context, improving resume shortlist rate."})
        if float(data['cgpa']) < 7.5:
            actions.append({"priority":"HIGH","action":"Academic Remedial Focus (Target >7.5 CGPA)","impact":"Broadens eligibility list for visiting campus recruiters."})
        if int(data['certifications']) < 2:
            actions.append({"priority":"MEDIUM","action":"Obtain 1-2 Technical Certifications","impact":"Validates specialized skills, improving callback rate."})
        if float(data['soft_skill_rating']) < 3.5:
            actions.append({"priority":"MEDIUM","action":"Soft Skills & Mock Interview Coaching","impact":"Polishes verbal confidence, reducing HR round failures."})
        if len(actions) < 3:
            actions.append({"priority":"LOW","action":"GitHub Project Portfolio Refinement","impact":"Keeps repository links competitive. Highlight quantified outcomes."})
            
        cursor.execute("""
            INSERT INTO student_profiles (
                user_id, course, year_of_graduation, region, sector, cgpa,
                internship_count, certifications, projects, aptitude_score, soft_skill_rating,
                institute_tier, placement_rate_hist, recruiter_count, cell_activity_score, salary_benchmark,
                job_demand, region_job_density, sector_trend, macro_index,
                applications_sent, interviews_attended, resume_updates, portal_activity_score, employability_score,
                prob_placed_3m, prob_placed_6m, prob_placed_12m, salary_low, salary_high,
                risk_score, risk_label, risk_drivers, next_best_actions, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            session['user_id'],
            data['course'],
            int(data.get('year_of_graduation', 2026)),
            data['region'],
            sector,
            float(data['cgpa']),
            int(data['internship_count']),
            int(data['certifications']),
            int(data['projects']),
            float(data['aptitude_score']),
            float(data['soft_skill_rating']),
            tier,
            t['pr'],
            t['rc'],
            t['ca'],
            t['sb'],
            job_demand,
            reg_density,
            sec_trend,
            0.65,
            int(data['applications_sent']),
            int(data['interviews_attended']),
            int(data['resume_updates']),
            float(data['portal_activity_score']),
            prediction['employability_score'],
            prediction['prob_placed_3m'],
            prediction['prob_placed_6m'],
            prediction['prob_placed_12m'],
            prediction['salary_low'],
            prediction['salary_high'],
            prediction['risk_score'],
            prediction['risk_level'],
            json.dumps(prediction['shap_reasons']),
            json.dumps(actions),
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))
        
        profile_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return redirect(url_for('result', profile_id=profile_id))
        
    except Exception as e:
        if is_api:
            return jsonify({'error': str(e)}), 500
        flash(f"Assessment calculation error: {str(e)}", "danger")
        return redirect(url_for('predict'))

@app.route('/result/<int:profile_id>')
def result(profile_id):
    if 'user_id' not in session:
        flash("Please log in to view results.", "danger")
        return redirect(url_for('login'))
        
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM student_profiles WHERE id = ?", (profile_id,))
    profile_row = cursor.fetchone()
    conn.close()
    
    if not profile_row:
        flash("Record not found.", "danger")
        return redirect(url_for('dashboard'))
        
    profile = dict(profile_row)
    
    student = {
        'course': profile['course'],
        'region': profile['region'],
        'cgpa': profile['cgpa'],
        'internship_count': profile['internship_count'],
        'certifications': profile['certifications'],
        'projects': profile['projects'],
        'aptitude_score': profile['aptitude_score'],
        'soft_skill_rating': profile['soft_skill_rating'],
        'institute_tier': profile['institute_tier'],
        'applications_sent': profile['applications_sent'],
        'interviews_attended': profile['interviews_attended'],
        'resume_updates': profile['resume_updates'],
        'portal_activity_score': profile['portal_activity_score']
    }
    
    prediction = {
        'prob_placed_3m': profile['prob_placed_3m'],
        'prob_placed_6m': profile['prob_placed_6m'],
        'prob_placed_12m': profile['prob_placed_12m'],
        'salary_low': profile['salary_low'],
        'salary_high': profile['salary_high'],
        'risk_score': profile['risk_score'],
        'risk_level': profile['risk_label'],
        'shap_reasons': json.loads(profile['risk_drivers']) if profile['risk_drivers'] else [],
        'employability_score': profile['employability_score']
    }
    
    return render_template('result.html', student=student, prediction=prediction, profile_id=profile_id)

@app.route('/report/<int:profile_id>')
def report(profile_id):
    if 'user_id' not in session:
        flash("Please log in to view reports.", "danger")
        return redirect(url_for('login'))
        
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM student_profiles WHERE id = ?", (profile_id,))
    profile_row = cursor.fetchone()
    
    if not profile_row:
        conn.close()
        flash("Record not found.", "danger")
        return redirect(url_for('dashboard'))
        
    profile = dict(profile_row)
    
    # Check if report is cached in DB
    if profile.get('llm_report'):
        llm_report = profile['llm_report']
        conn.close()
    else:
        # Generate new report
        student = {
            'course': profile['course'],
            'region': profile['region'],
            'cgpa': profile['cgpa'],
            'internship_count': profile['internship_count'],
            'certifications': profile['certifications'],
            'projects': profile['projects'],
            'aptitude_score': profile['aptitude_score'],
            'soft_skill_rating': profile['soft_skill_rating'],
            'institute_tier': profile['institute_tier'],
            'applications_sent': profile['applications_sent'],
            'interviews_attended': profile['interviews_attended'],
            'resume_updates': profile['resume_updates'],
            'portal_activity_score': profile['portal_activity_score']
        }
        
        prediction = {
            'prob_placed_3m': profile['prob_placed_3m'] * 100,
            'prob_placed_6m': profile['prob_placed_6m'] * 100,
            'prob_placed_12m': profile['prob_placed_12m'] * 100,
            'salary_low': profile['salary_low'],
            'salary_high': profile['salary_high'],
            'risk_score': profile['risk_score'] * 100,
            'risk_label': profile['risk_label'],
            'shap_reasons': json.loads(profile['risk_drivers']) if profile['risk_drivers'] else []
        }
        
        prompt = create_career_risk_prompt(student, prediction, prediction['shap_reasons'])
        llm_report = generate_ai_report(prompt)
        
        # Cache report in DB
        cursor.execute("UPDATE student_profiles SET llm_report = ? WHERE id = ?", (llm_report, profile_id))
        conn.commit()
        conn.close()
        
    # Format markdown report into HTML
    html_report = markdown_to_html(llm_report)
    
    # Map predictions back for report header cards
    prediction = {
        'placement_probability': int(profile['prob_placed_6m'] * 100),
        'predicted_salary': int((profile['salary_low'] + profile['salary_high'])/2 / 100000) if profile['salary_low'] > 0 else 0,
        'risk_level': profile['risk_label']
    }
    
    return render_template('report.html', html_report=html_report, prediction=prediction, profile_id=profile_id)

@app.route('/download-report/<int:profile_id>')
def download_report(profile_id):
    if 'user_id' not in session:
        flash("Please log in to download reports.", "danger")
        return redirect(url_for('login'))
        
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM student_profiles WHERE id = ?", (profile_id,))
    profile_row = cursor.fetchone()
    
    if not profile_row:
        conn.close()
        flash("Record not found.", "danger")
        return redirect(url_for('dashboard'))
        
    profile = dict(profile_row)
    llm_report = profile.get('llm_report')
    
    student = {
        'course': profile['course'],
        'region': profile['region'],
        'cgpa': profile['cgpa'],
        'internship_count': profile['internship_count'],
        'certifications': profile['certifications'],
        'projects': profile['projects'],
        'aptitude_score': profile['aptitude_score'],
        'soft_skill_rating': profile['soft_skill_rating'],
        'institute_tier': profile['institute_tier'],
        'applications_sent': profile['applications_sent'],
        'interviews_attended': profile['interviews_attended'],
        'resume_updates': profile['resume_updates'],
        'portal_activity_score': profile['portal_activity_score']
    }
    
    prediction = {
        'prob_placed_3m': int(profile['prob_placed_3m'] * 100),
        'prob_placed_6m': int(profile['prob_placed_6m'] * 100),
        'prob_placed_12m': int(profile['prob_placed_12m'] * 100),
        'salary_low': profile['salary_low'],
        'salary_high': profile['salary_high'],
        'risk_score': int(profile['risk_score'] * 100),
        'risk_level': profile['risk_label'],
        'shap_reasons': json.loads(profile['risk_drivers']) if profile['risk_drivers'] else []
    }
    
    if not llm_report:
        prompt = create_career_risk_prompt(student, prediction, prediction['shap_reasons'])
        llm_report = generate_ai_report(prompt)
        cursor.execute("UPDATE student_profiles SET llm_report = ? WHERE id = ?", (llm_report, profile_id))
        conn.commit()
        
    conn.close()
    
    # Create temp PDF file
    temp_dir = tempfile.gettempdir()
    pdf_filename = f"placement_risk_report_{profile_id}.pdf"
    pdf_path = os.path.join(temp_dir, pdf_filename)
    
    generate_pdf(student, prediction, llm_report, pdf_path)
    
    return send_file(
        pdf_path,
        as_attachment=True,
        download_name=f"EduLoan_CareerRisk_Report_{profile_id}.pdf"
    )

# ─── API HEALTH CHECK ────────────────────────────────────────────────

@app.route('/health')
def health():
    return jsonify({'status': 'ok', 'models_loaded': True})

if __name__ == '__main__':
    app.run(debug=True, port=5050)
