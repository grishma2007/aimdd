from flask import Flask, request, jsonify, render_template, session, redirect, url_for
from flask_cors import CORS
import os
import sys
import re
import joblib
import pandas as pd
import sqlite3

# Ensure local backend directory is first in sys.path to avoid collisions
sys.path.insert(0, os.path.dirname(__file__))

# Import our custom modules
from database import get_db_connection
from custom_validators import validate_json, validate_email, validate_phone, validate_password
from auth_utils import hash_password, check_password
from resume_parser import extract_skills_from_text
from matching import match_student_to_job
from recommender import recommend_skills

# Setup Flask with templates and static assets
STATIC_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'static'))
TEMPLATES_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'templates'))

app = Flask(__name__, static_folder=STATIC_DIR, template_folder=TEMPLATES_DIR)
app.secret_key = 'careerai_secret_key_production_grade_2026'
CORS(app)

# ==============================================================================
# MULTI-PAGE STREAMLIT-STYLE ROUTES
# ==============================================================================

@app.route('/')
def home():
    """Serves landing/auth page (no sidebar). If logged in, routes to role dashboard."""
    if session.get('user'):
        role = session.get('role', session['user'].get('role'))
        if role == 'Student':
            return redirect('/student/dashboard')
        elif role == 'Recruiter':
            return redirect('/recruiter/dashboard')
    return render_template('auth.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

# --- Student Pages ---

@app.route('/student/dashboard')
def student_dashboard():
    user = session.get('user')
    if not user or session.get('role') != 'Student':
        return redirect('/')
    return render_template('student/dashboard.html', user=user, role='Student', active_page='dashboard')

@app.route('/student/profile')
def student_profile():
    user = session.get('user')
    if not user or session.get('role') != 'Student':
        return redirect('/')
    return render_template('student/profile.html', user=user, role='Student', active_page='profile')

@app.route('/student/career-prediction')
def student_career():
    user = session.get('user')
    if not user or session.get('role') != 'Student':
        return redirect('/')
    return render_template('student/career_prediction.html', user=user, role='Student', active_page='career')

@app.route('/student/academic-risk')
def student_risk():
    user = session.get('user')
    if not user or session.get('role') != 'Student':
        return redirect('/')
    return render_template('student/academic_risk.html', user=user, role='Student', active_page='risk')

@app.route('/student/recommendations')
def student_recommendations():
    user = session.get('user')
    if not user or session.get('role') != 'Student':
        return redirect('/')
    return render_template('student/recommendations.html', user=user, role='Student', active_page='recommendations')

# --- Recruiter Pages ---

@app.route('/recruiter/dashboard')
def recruiter_dashboard():
    user = session.get('user')
    if not user or session.get('role') != 'Recruiter':
        return redirect('/')
    return render_template('recruiter/dashboard.html', user=user, role='Recruiter', active_page='dashboard')

@app.route('/recruiter/profile')
def recruiter_profile():
    user = session.get('user')
    if not user or session.get('role') != 'Recruiter':
        return redirect('/')
    return render_template('recruiter/profile.html', user=user, role='Recruiter', active_page='profile')

@app.route('/recruiter/post-job')
def recruiter_post_job():
    user = session.get('user')
    if not user or session.get('role') != 'Recruiter':
        return redirect('/')
    return render_template('recruiter/post_job.html', user=user, role='Recruiter', active_page='post_job')

@app.route('/recruiter/candidate-ranking')
def recruiter_candidate_ranking():
    user = session.get('user')
    if not user or session.get('role') != 'Recruiter':
        return redirect('/')
    return render_template('recruiter/candidate_ranking.html', user=user, role='Recruiter', active_page='candidate_ranking')

# Load Models globally
MODELS_DIR = os.path.join(os.path.dirname(__file__), '..', 'models')
try:
    career_model = joblib.load(os.path.join(MODELS_DIR, 'career_model.pkl'))
    career_le = joblib.load(os.path.join(MODELS_DIR, 'career_le.pkl'))
    career_features = joblib.load(os.path.join(MODELS_DIR, 'career_features.pkl'))
    
    risk_model = joblib.load(os.path.join(MODELS_DIR, 'risk_model.pkl'))
    risk_le = joblib.load(os.path.join(MODELS_DIR, 'risk_le.pkl'))
    risk_features = joblib.load(os.path.join(MODELS_DIR, 'risk_features.pkl'))
except Exception as e:
    print(f"Warning: Models not loaded. Please ensure Phase 2 completed. Error: {e}")

# --- AUTHENTICATION ENDPOINTS ---

@app.route('/auth/register', methods=['POST'])
def register():
    data = request.json
    if not data:
        return jsonify({"error": "No registration data provided."}), 400

    role = data.get('role')
    if role not in ('Student', 'Recruiter'):
        return jsonify({"error": "Invalid role specified. Must be 'Student' or 'Recruiter'."}), 400

    # Common required fields
    common_fields = ['full_name', 'email', 'phone', 'password', 'confirm_password']
    valid, msg = validate_json(data, common_fields)
    if not valid:
        return jsonify({"error": msg}), 400

    full_name = data['full_name'].strip()
    email = data['email'].strip().lower()
    phone = data['phone'].strip()
    password = data['password']
    confirm_password = data['confirm_password']

    # Role specific validations
    if role == 'Student':
        valid, msg = validate_json(data, ['college', 'degree'])
        if not valid:
            return jsonify({"error": msg}), 400
        college = data['college'].strip()
        degree = data['degree'].strip()
    else:
        valid, msg = validate_json(data, ['company', 'designation'])
        if not valid:
            return jsonify({"error": msg}), 400
        company = data['company'].strip()
        designation = data['designation'].strip()

    # Form format validations
    if not validate_email(email):
        return jsonify({"error": "Please enter a valid email address (e.g., user@example.com)."}), 400

    if not validate_phone(phone):
        return jsonify({"error": "Please enter a valid 10-15 digit phone number."}), 400

    is_valid_pwd, pwd_msg = validate_password(password)
    if not is_valid_pwd:
        return jsonify({"error": pwd_msg}), 400

    if password != confirm_password:
        return jsonify({"error": "Passwords do not match."}), 400

    conn = get_db_connection()
    cursor = conn.cursor()

    # Check for duplicate email across users
    existing_user = cursor.execute("SELECT user_id, role FROM users WHERE email = ? COLLATE NOCASE", (email,)).fetchone()
    if existing_user:
        conn.close()
        return jsonify({"error": f"An account with this email is already registered as a {existing_user['role']}. Please log in."}), 409

    try:
        pwd_hash = hash_password(password)
        cursor.execute('''
            INSERT INTO users (full_name, email, phone, password_hash, role)
            VALUES (?, ?, ?, ?, ?)
        ''', (full_name, email, phone, pwd_hash, role))
        user_id = cursor.lastrowid

        user_response = {
            "user_id": user_id,
            "full_name": full_name,
            "email": email,
            "phone": phone,
            "role": role
        }

        if role == 'Student':
            cursor.execute('''
                INSERT INTO students (user_id, name, email, phone, college, degree, branch, cgpa, attendance, year, career_goal)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (user_id, full_name, email, phone, college, degree, degree, 8.0, 80.0, 1, ''))
            student_id = cursor.lastrowid
            user_response.update({
                "student_id": student_id,
                "college": college,
                "degree": degree,
                "branch": degree,
                "cgpa": 8.0,
                "attendance": 80.0,
                "year": 1,
                "career_goal": "",
                "skills": []
            })
        else:
            cursor.execute('''
                INSERT INTO recruiters (user_id, name, company, email, phone, designation)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (user_id, full_name, company, email, phone, designation))
            recruiter_id = cursor.lastrowid
            user_response.update({
                "recruiter_id": recruiter_id,
                "company": company,
                "designation": designation
            })

        conn.commit()
        conn.close()
        session['user'] = user_response
        session['role'] = role
        return jsonify({"message": f"{role} registration successful!", "user": user_response}), 201

    except Exception as e:
        conn.close()
        return jsonify({"error": f"Registration failed: {str(e)}"}), 500


@app.route('/auth/login', methods=['POST'])
def login():
    data = request.json
    valid, msg = validate_json(data, ['email', 'password', 'role'])
    if not valid:
        return jsonify({"error": msg}), 400

    email = data['email'].strip().lower()
    password = data['password']
    role = data['role'].strip()

    conn = get_db_connection()
    user = conn.execute("SELECT * FROM users WHERE email = ? COLLATE NOCASE AND role = ?", (email, role)).fetchone()

    if not user:
        # Check if email exists under the other role
        other_user = conn.execute("SELECT role FROM users WHERE email = ? COLLATE NOCASE", (email,)).fetchone()
        conn.close()
        if other_user:
            return jsonify({"error": f"This email is registered under '{other_user['role']}'. Please switch to the {other_user['role']} tab to log in."}), 400
        return jsonify({"error": "No account found with this email. Please register first."}), 404

    # Verify password hash
    if not check_password(password, user['password_hash']):
        conn.close()
        return jsonify({"error": "Incorrect password. Please try again."}), 401

    user_dict = {
        "user_id": user['user_id'],
        "full_name": user['full_name'],
        "email": user['email'],
        "phone": user['phone'],
        "role": user['role']
    }

    if role == 'Student':
        student = conn.execute("SELECT * FROM students WHERE user_id = ? OR email = ? COLLATE NOCASE", (user['user_id'], user['email'])).fetchone()
        if student:
            skills_rows = conn.execute("SELECT skill FROM student_skills WHERE student_id = ?", (student['student_id'],)).fetchall()
            user_dict.update({
                "student_id": student['student_id'],
                "name": student['name'],
                "college": student['college'] if 'college' in student.keys() and student['college'] else '',
                "degree": student['degree'] if 'degree' in student.keys() and student['degree'] else '',
                "branch": student['branch'] or 'Computer Science',
                "cgpa": student['cgpa'] if student['cgpa'] is not None else 8.0,
                "attendance": student['attendance'] if student['attendance'] is not None else 80.0,
                "year": student['year'] if student['year'] is not None else 1,
                "career_goal": student['career_goal'] or '',
                "skills": [r['skill'] for r in skills_rows]
            })
        else:
            user_dict.update({
                "student_id": None,
                "skills": [],
                "cgpa": 8.0
            })
    else:
        recruiter = conn.execute("SELECT * FROM recruiters WHERE user_id = ? OR email = ? COLLATE NOCASE", (user['user_id'], user['email'])).fetchone()
        if recruiter:
            user_dict.update({
                "recruiter_id": recruiter['recruiter_id'],
                "recruiter_name": recruiter['name'],
                "company": recruiter['company'],
                "recruiter_email": recruiter['email'],
                "designation": recruiter['designation'] if 'designation' in recruiter.keys() and recruiter['designation'] else ''
            })
        else:
            user_dict.update({
                "recruiter_id": 1,
                "recruiter_name": user['full_name'],
                "company": "Company",
                "recruiter_email": user['email']
            })

    conn.close()
    session['user'] = user_dict
    session['role'] = role
    return jsonify({"message": "Login successful!", "user": user_dict}), 200


@app.route('/auth/reset_password', methods=['POST'])
def reset_password():
    data = request.json
    valid, msg = validate_json(data, ['email', 'phone', 'role', 'new_password', 'confirm_password'])
    if not valid:
        return jsonify({"error": msg}), 400

    email = data['email'].strip().lower()
    phone = data['phone'].strip()
    role = data['role'].strip()
    new_password = data['new_password']
    confirm_password = data['confirm_password']

    if new_password != confirm_password:
        return jsonify({"error": "New passwords do not match."}), 400

    is_valid_pwd, pwd_msg = validate_password(new_password)
    if not is_valid_pwd:
        return jsonify({"error": pwd_msg}), 400

    conn = get_db_connection()
    user = conn.execute("SELECT * FROM users WHERE email = ? COLLATE NOCASE AND role = ?", (email, role)).fetchone()
    if not user:
        conn.close()
        return jsonify({"error": f"No {role} account found with that email."}), 404

    # Phone number verification (match last 10 digits to allow flexible formatting)
    clean_input_phone = re.sub(r'[\s\-()]', '', phone)
    clean_user_phone = re.sub(r'[\s\-()]', '', user['phone'])

    if clean_input_phone[-10:] != clean_user_phone[-10:]:
        conn.close()
        return jsonify({"error": "Verification failed: Provided phone number does not match the registered phone number."}), 400

    new_hash = hash_password(new_password)
    conn.execute("UPDATE users SET password_hash = ? WHERE user_id = ?", (new_hash, user['user_id']))
    conn.commit()
    conn.close()

    return jsonify({"message": "Password reset successfully! You can now log in with your new password."}), 200


# --- ML ENDPOINTS ---

@app.route('/predict_career', methods=['POST'])
def predict_career():
    data = request.json
    valid, msg = validate_json(data, ['skills', 'cgpa'])
    if not valid: return jsonify({"error": msg}), 400

    skills = data['skills']
    cgpa = data['cgpa']

    # Build input array
    input_dict = {f: 0 for f in career_features}
    input_dict['CGPA'] = cgpa
    for skill in skills:
        if skill in input_dict:
            input_dict[skill] = 1

    input_df = pd.DataFrame([input_dict])
    pred = career_model.predict(input_df)
    role = career_le.inverse_transform(pred)[0]

    return jsonify({"predicted_role": role})

@app.route('/predict_risk', methods=['POST'])
def predict_risk():
    data = request.json
    required = ['attendance', 'internal_marks', 'study_hours', 'backlogs', 'cgpa']
    valid, msg = validate_json(data, required)
    if not valid: return jsonify({"error": msg}), 400

    input_dict = {
        'Attendance': data['attendance'],
        'Internal_Marks': data['internal_marks'],
        'Study_Hours': data['study_hours'],
        'Backlogs': data['backlogs'],
        'CGPA': data['cgpa']
    }
    input_df = pd.DataFrame([input_dict])
    pred = risk_model.predict(input_df)
    risk = risk_le.inverse_transform(pred)[0]

    return jsonify({"risk_level": risk})

@app.route('/extract_skills', methods=['POST'])
def extract_skills():
    data = request.json
    valid, msg = validate_json(data, ['text'])
    if not valid: return jsonify({"error": msg}), 400

    skills = extract_skills_from_text(data['text'])
    return jsonify({"skills": skills})

@app.route('/recommend', methods=['POST'])
def recommend():
    data = request.json
    valid, msg = validate_json(data, ['skills'])
    if not valid: return jsonify({"error": msg}), 400

    recommended = recommend_skills(data['skills'])
    return jsonify({"recommended_skills": list(recommended)})

@app.route('/match_jobs', methods=['POST'])
def match_jobs():
    data = request.json
    valid, msg = validate_json(data, ['skills', 'cgpa'])
    if not valid: return jsonify({"error": msg}), 400
    
    student_skills = data['skills']
    cgpa = data['cgpa']

    conn = get_db_connection()
    jobs = conn.execute("SELECT * FROM jobs").fetchall()
    conn.close()

    matches = []
    for job in jobs:
        req_skills = [s.strip() for s in job['required_skills'].split(',')]
        if cgpa >= job['min_cgpa']:
            score = match_student_to_job(student_skills, req_skills)
            matches.append({
                "job_id": job['job_id'],
                "title": job['title'],
                "company_id": job['recruiter_id'],
                "required_skills": job['required_skills'],
                "match_score": score
            })
            
    matches.sort(key=lambda x: x['match_score'], reverse=True)
    return jsonify({"matches": matches})

# --- CRUD ENDPOINTS ---

@app.route('/students/<int:student_id>', methods=['DELETE'])
def delete_student(student_id):
    conn = get_db_connection()
    # Delete related records first
    conn.execute("DELETE FROM student_skills WHERE student_id=?", (student_id,))
    conn.execute("DELETE FROM applications WHERE student_id=?", (student_id,))
    # Delete the student
    cursor = conn.execute("DELETE FROM students WHERE student_id=?", (student_id,))
    conn.commit()
    conn.close()
    
    if cursor.rowcount == 0:
        return jsonify({"error": "Student not found"}), 404
    return jsonify({"message": "Profile deleted successfully"}), 200

@app.route('/students/<int:student_id>', methods=['GET'])
def get_student(student_id):
    conn = get_db_connection()
    student = conn.execute("SELECT * FROM students WHERE student_id=?", (student_id,)).fetchone()
    if not student:
        conn.close()
        return jsonify({"error": "Student not found"}), 404
    
    skills_rows = conn.execute("SELECT skill FROM student_skills WHERE student_id=?", (student_id,)).fetchall()
    skills = [row['skill'] for row in skills_rows]
    conn.close()
    
    student_dict = dict(student)
    student_dict['skills'] = skills
    return jsonify(student_dict)

@app.route('/students', methods=['GET'])
def get_students():
    conn = get_db_connection()
    students = conn.execute("SELECT * FROM students").fetchall()
    conn.close()
    return jsonify([dict(s) for s in students])

@app.route('/students', methods=['POST'])
def create_student():
    data = request.json
    valid, msg = validate_json(data, ['name', 'email', 'cgpa'])
    if not valid: return jsonify({"error": msg}), 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Check if student already exists by email to update or insert
        existing = cursor.execute("SELECT student_id FROM students WHERE email = ? COLLATE NOCASE", (data['email'].strip(),)).fetchone()
        if existing:
            student_id = existing['student_id']
            cursor.execute('''
                UPDATE students SET name=?, branch=?, cgpa=?, attendance=?, year=?, career_goal=?
                WHERE student_id=?
            ''', (data['name'], data.get('branch',''), data['cgpa'], data.get('attendance',0), data.get('year',1), data.get('career_goal',''), student_id))
            # Delete existing skills and re-insert
            cursor.execute("DELETE FROM student_skills WHERE student_id=?", (student_id,))
        else:
            cursor.execute("INSERT INTO students (name, email, branch, cgpa, attendance, year, career_goal) VALUES (?, ?, ?, ?, ?, ?, ?)",
                           (data['name'], data['email'], data.get('branch',''), data['cgpa'], data.get('attendance',0), data.get('year',1), data.get('career_goal','')))
            student_id = cursor.lastrowid
        
        skills = data.get('skills', [])
        for skill in skills:
            cursor.execute("INSERT INTO student_skills (student_id, skill) VALUES (?, ?)", (student_id, skill))
            
        conn.commit()
        conn.close()
        return jsonify({"student_id": student_id, "message": "Saved successfully"}), 201
    except sqlite3.IntegrityError:
        return jsonify({"error": "Email already exists"}), 400

@app.route('/students/<int:student_id>', methods=['PUT'])
def update_student(student_id):
    data = request.json or {}
    conn = get_db_connection()
    cursor = conn.cursor()
    student = cursor.execute("SELECT * FROM students WHERE student_id=?", (student_id,)).fetchone()
    if not student:
        conn.close()
        return jsonify({"error": "Student not found"}), 404

    fields = ['name', 'email', 'branch', 'cgpa', 'attendance', 'year', 'career_goal', 'phone', 'college', 'degree']
    updates = []
    values = []
    for f in fields:
        if f in data:
            updates.append(f"{f}=?")
            values.append(data[f])
    if updates:
        values.append(student_id)
        cursor.execute(f"UPDATE students SET {', '.join(updates)} WHERE student_id=?", values)

    if 'skills' in data:
        skills = data['skills']
        if isinstance(skills, str):
            skills = [s.strip() for s in skills.split(',') if s.strip()]
        cursor.execute("DELETE FROM student_skills WHERE student_id=?", (student_id,))
        for skill in skills:
            cursor.execute("INSERT INTO student_skills (student_id, skill) VALUES (?, ?)", (student_id, skill))

    conn.commit()
    conn.close()
    return jsonify({"student_id": student_id, "message": "Updated successfully"}), 200


@app.route('/students/<int:student_id>/resume_analysis', methods=['GET'])
def get_resume_analysis(student_id):
    conn = get_db_connection()
    try:
        row = conn.execute("SELECT * FROM resume_analysis WHERE student_id=?", (student_id,)).fetchone()
    except Exception:
        conn.close()
        return jsonify({"error": "resume_analysis table not found"}), 500
    conn.close()
    if not row:
        return jsonify({}), 200
    result = dict(row)
    return jsonify(result), 200


@app.route('/students/<int:student_id>/resume_analysis', methods=['POST'])
def save_resume_analysis(student_id):
    data = request.json or {}
    import json as _json
    raw = data.get('result') or {}
    raw_str = _json.dumps(raw) if isinstance(raw, dict) else str(raw)
    conn = get_db_connection()
    try:
        conn.execute('''
            INSERT INTO resume_analysis (student_id, resume_name, skill_score, word_count,
                contact_name, contact_email, contact_phone, contact_github, contact_linkedin, raw_json)
            VALUES (?,?,?,?,?,?,?,?,?,?)
            ON CONFLICT(student_id) DO UPDATE SET
                resume_name=excluded.resume_name, skill_score=excluded.skill_score,
                word_count=excluded.word_count, contact_name=excluded.contact_name,
                contact_email=excluded.contact_email, contact_phone=excluded.contact_phone,
                contact_github=excluded.contact_github, contact_linkedin=excluded.contact_linkedin,
                raw_json=excluded.raw_json, updated_at=CURRENT_TIMESTAMP
        ''', (
            student_id,
            data.get('resume_name', ''),
            data.get('skill_score', 0),
            data.get('word_count', 0),
            data.get('contact_name', ''),
            data.get('contact_email', ''),
            data.get('contact_phone', ''),
            data.get('contact_github', ''),
            data.get('contact_linkedin', ''),
            raw_str
        ))
        conn.commit()
    except Exception as e:
        conn.close()
        return jsonify({"error": str(e)}), 500
    conn.close()
    return jsonify({"message": "Resume analysis saved"}), 201


@app.route('/jobs', methods=['GET'])
def get_jobs():
    conn = get_db_connection()
    jobs = conn.execute("SELECT jobs.*, recruiters.company FROM jobs JOIN recruiters ON jobs.recruiter_id = recruiters.recruiter_id").fetchall()
    conn.close()
    return jsonify([dict(j) for j in jobs])

@app.route('/jobs', methods=['POST'])
def create_job():
    data = request.json
    valid, msg = validate_json(data, ['recruiter_id', 'title', 'required_skills'])
    if not valid: return jsonify({"error": msg}), 400
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO jobs (recruiter_id, title, description, required_skills, min_cgpa, type) VALUES (?, ?, ?, ?, ?, ?)",
                   (data['recruiter_id'], data['title'], data.get('description',''), data['required_skills'], data.get('min_cgpa',0), data.get('type','Full-time')))
    conn.commit()
    job_id = cursor.lastrowid
    conn.close()
    return jsonify({"job_id": job_id, "message": "Created successfully"}), 201

@app.route('/applications', methods=['POST'])
def apply_job():
    data = request.json
    valid, msg = validate_json(data, ['student_id', 'job_id', 'match_score'])
    if not valid: return jsonify({"error": msg}), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    existing = cursor.execute("SELECT * FROM applications WHERE student_id=? AND job_id=?", (data['student_id'], data['job_id'])).fetchone()
    if existing:
        conn.close()
        return jsonify({"error": "Already applied to this job."}), 400

    cursor.execute("INSERT INTO applications (student_id, job_id, match_score, status) VALUES (?, ?, ?, ?)",
                   (data['student_id'], data['job_id'], data['match_score'], 'Applied'))
    conn.commit()
    conn.close()
    return jsonify({"message": "Application submitted."}), 201

@app.route('/rank_candidates/<int:job_id>', methods=['GET'])
def rank_candidates(job_id):
    conn = get_db_connection()
    query = '''
        SELECT applications.app_id, students.name, students.email, students.cgpa, applications.match_score, applications.status
        FROM applications
        JOIN students ON applications.student_id = students.student_id
        WHERE applications.job_id = ?
        ORDER BY applications.match_score DESC, students.cgpa DESC
    '''
    candidates = conn.execute(query, (job_id,)).fetchall()
    conn.close()
    return jsonify([dict(c) for c in candidates])

@app.route('/applications/<int:app_id>/status', methods=['PATCH', 'POST'])
def update_application_status(app_id):
    data = request.json or {}
    new_status = data.get('status')
    if not new_status:
        return jsonify({"error": "Status is required"}), 400
    conn = get_db_connection()
    conn.execute("UPDATE applications SET status = ? WHERE app_id = ?", (new_status, app_id))
    conn.commit()
    conn.close()
    return jsonify({"message": f"Status updated to {new_status}"}), 200

@app.route('/recruiters/<int:recruiter_id>', methods=['PUT', 'POST'])
def update_recruiter(recruiter_id):
    data = request.json or {}
    name = data.get('name')
    company = data.get('company')
    email = data.get('email')
    phone = data.get('phone', '')
    designation = data.get('designation', '')
    if not (name and company and email):
        return jsonify({"error": "Name, company, and email are required"}), 400
    conn = get_db_connection()
    conn.execute('''
        UPDATE recruiters SET name = ?, company = ?, email = ?, phone = ?, designation = ?
        WHERE recruiter_id = ?
    ''', (name, company, email, phone, designation, recruiter_id))
    conn.commit()
    conn.close()
    return jsonify({"message": "Recruiter profile updated successfully"}), 200


# ── Resume Analysis Endpoint ──────────────────────────────────────────────────
@app.route('/analyze_resume', methods=['POST'])
def analyze_resume():
    """Accept PDF or image resume upload, extract text and return parsed sections."""
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'Empty filename'}), 400

    file_bytes = file.read()
    mime = file.content_type or ''
    filename = file.filename.lower()

    text = ''
    ocr_note = None

    try:
        if 'pdf' in mime or filename.endswith('.pdf'):
            # PDF: use pymupdf for text extraction
            try:
                import pymupdf as fitz
            except ImportError:
                import fitz
            doc = fitz.open(stream=file_bytes, filetype='pdf')
            for page in doc:
                text += page.get_text() + '\n'
            doc.close()

        elif any(filename.endswith(ext) for ext in ['.jpg', '.jpeg', '.png', '.bmp', '.tiff']):
            # Image: try pytesseract
            try:
                import pytesseract
                from PIL import Image
                import io
                img = Image.open(io.BytesIO(file_bytes))
                text = pytesseract.image_to_string(img)
            except Exception:
                ocr_note = 'OCR not available. For best results, upload a text-based PDF.'
                text = ''
        else:
            return jsonify({'error': 'Unsupported file type. Upload PDF, JPG, JPEG, or PNG.'}), 415

    except Exception as e:
        return jsonify({'error': f'Text extraction failed: {str(e)}'}), 500

    if not text.strip():
        return jsonify({
            'result': None,
            'warning': ocr_note or 'No text could be extracted from this file.'
        }), 200

    # Import parser (relative path)
    import sys, os
    sys.path.insert(0, os.path.dirname(__file__))
    from resume_parser import parse_resume_sections

    result = parse_resume_sections(text)

    response = {'result': result}
    if ocr_note:
        response['warning'] = ocr_note
    return jsonify(response), 200


if __name__ == '__main__':
    app.run(debug=True, port=5000)

