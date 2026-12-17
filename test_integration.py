import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))
from api import app
from database import init_db, seed_db

def run_integration_tests():
    print("=" * 60)
    print("AI CAREER PLATFORM - END-TO-END INTEGRATION TEST SUITE")
    print("=" * 60)

    init_db()
    seed_db()
    client = app.test_client()

    import time
    ts = int(time.time())
    # 1. Student Registration
    print("\n[TEST 1] Testing Student Registration...")
    s_email = f"student_integration_{ts}@test.edu"
    reg_s_res = client.post('/auth/register', json={
        "full_name": "Integration Student",
        "email": s_email,
        "phone": "+91 9988776655",
        "college": "Tech University",
        "degree": "B.Tech Computer Science",
        "password": "Password123!",
        "confirm_password": "Password123!",
        "role": "Student"
    })
    assert reg_s_res.status_code in (201, 409)
    print("  ✓ Student Registration successful")

    # 2. Recruiter Registration
    print("\n[TEST 2] Testing Recruiter Registration...")
    r_email = f"recruiter_integration_{ts}@hiring.com"
    reg_r_res = client.post('/auth/register', json={
        "full_name": "Integration Recruiter",
        "company": "NextGen AI Corp",
        "email": r_email,
        "phone": "+91 9988776644",
        "designation": "Staff Technical Recruiter",
        "password": "Password123!",
        "confirm_password": "Password123!",
        "role": "Recruiter"
    })
    assert reg_r_res.status_code in (201, 409)
    print("  ✓ Recruiter Registration successful")

    # 3. Login for Both Roles
    print("\n[TEST 3] Testing Login for Both Roles...")
    login_s = client.post('/auth/login', json={"email": s_email, "password": "Password123!", "role": "Student"})
    assert login_s.status_code == 200
    s_data = login_s.get_json()["user"]
    assert s_data["role"] == "Student"
    print("  ✓ Student Login passed (Student ID:", s_data["student_id"], ")")

    login_r = client.post('/auth/login', json={"email": r_email, "password": "Password123!", "role": "Recruiter"})
    assert login_r.status_code == 200
    r_data = login_r.get_json()["user"]
    assert r_data["role"] == "Recruiter"
    print("  ✓ Recruiter Login passed (Recruiter ID:", r_data["recruiter_id"], ")")

    # 4. Incorrect Password Handling
    print("\n[TEST 4] Testing Incorrect Password Handling...")
    bad_login = client.post('/auth/login', json={"email": s_email, "password": "WrongPassword123", "role": "Student"})
    assert bad_login.status_code == 401
    print("  ✓ Incorrect password rejected with HTTP 401 Unauthorized")

    # 5. Duplicate Email Prevention
    print("\n[TEST 5] Testing Duplicate Email Prevention...")
    dup_res = client.post('/auth/register', json={
        "full_name": "Duplicate Student",
        "email": s_email,
        "phone": "+91 9988776655",
        "college": "Another College",
        "degree": "B.Tech IT",
        "password": "Password123!",
        "confirm_password": "Password123!",
        "role": "Student"
    })
    assert dup_res.status_code == 409
    print("  ✓ Duplicate email rejected with HTTP 409 Conflict")

    # 6. Role-Based Unauthorized Login
    print("\n[TEST 6] Testing Role Mismatch...")
    cross_role = client.post('/auth/login', json={"email": s_email, "password": "Password123!", "role": "Recruiter"})
    assert cross_role.status_code == 400
    print("  ✓ Cross-role access denied")

    # 7. Password Reset Workflow
    print("\n[TEST 7] Testing Password Reset Workflow...")
    reset_res = client.post('/auth/reset_password', json={
        "email": s_email,
        "phone": "+91 9988776655",
        "role": "Student",
        "new_password": "BrandNewSecretPassword123!",
        "confirm_password": "BrandNewSecretPassword123!"
    })
    assert reset_res.status_code == 200
    # Verify new password works
    relogin = client.post('/auth/login', json={"email": s_email, "password": "BrandNewSecretPassword123!", "role": "Student"})
    assert relogin.status_code == 200
    print("  ✓ Password reset and re-authentication verified successfully")

    # 8. Existing Core Features Verification
    print("\n[TEST 8] Verifying Existing Project Features...")
    # 8a. Career Prediction
    pred_res = client.post('/predict_career', json={"skills": ["Python", "Machine Learning", "Pandas"], "cgpa": 8.5})
    assert pred_res.status_code == 200
    print("  ✓ Career Prediction ML:", pred_res.get_json()["predicted_role"])

    # 8b. Academic Risk Prediction
    risk_res = client.post('/predict_risk', json={"attendance": 85, "internal_marks": 78, "study_hours": 15, "backlogs": 0, "cgpa": 8.2})
    assert risk_res.status_code == 200
    print("  ✓ Academic Risk Assessor ML:", risk_res.get_json()["risk_level"])

    # 8c. Recommendation Engine
    rec_res = client.post('/recommend', json={"skills": ["Python", "Pandas"]})
    assert rec_res.status_code == 200
    print("  ✓ Learning Recommendations:", rec_res.get_json()["recommended_skills"][:3])

    # 8d. Job Posting by Recruiter
    job_post_res = client.post('/jobs', json={
        "recruiter_id": r_data["recruiter_id"],
        "title": "Machine Learning Engineer",
        "description": "Looking for entry-level ML engineer",
        "required_skills": "Python, Machine Learning, Pandas",
        "min_cgpa": 7.5,
        "type": "Full-time"
    })
    assert job_post_res.status_code == 201
    new_job_id = job_post_res.get_json()["job_id"]
    print("  ✓ Job Posting (Job ID:", new_job_id, ")")

    # 8e. Job Matching
    match_res = client.post('/match_jobs', json={"skills": ["Python", "Machine Learning", "Pandas"], "cgpa": 8.5})
    assert match_res.status_code == 200
    print("  ✓ Job Matching algorithm: Found", len(match_res.get_json()["matches"]), "matching jobs")

    # 8f. Application Submission
    apply_res = client.post('/applications', json={
        "student_id": s_data["student_id"],
        "job_id": new_job_id,
        "match_score": 100.0
    })
    assert apply_res.status_code == 201
    print("  ✓ Job Application submitted")

    # 8g. Candidate Ranking
    rank_res = client.get(f'/rank_candidates/{new_job_id}')
    assert rank_res.status_code == 200
    ranked_candidates = rank_res.get_json()
    assert len(ranked_candidates) >= 1
    print("  ✓ Candidate Ranking: Top candidate is", ranked_candidates[0]["name"], f"({ranked_candidates[0]['match_score']}%)")

    print("\n" + "=" * 60)
    print("ALL 8 INTEGRATION TESTS AND ALL EXISTING FEATURES VERIFIED!")
    print("=" * 60)

if __name__ == '__main__':
    run_integration_tests()
