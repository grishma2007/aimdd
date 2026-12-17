import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))
print("Importing app from api...", flush=True)
from api import app
print("App imported successfully!", flush=True)

client = app.test_client()

# 1. Test Seeded Student Login (Alice)
print("1. Testing Student Login (Alice)...", flush=True)
res = client.post('/auth/login', json={
    "email": "alice@example.com",
    "password": "Student@123",
    "role": "Student"
})
assert res.status_code == 200, f"Expected 200, got {res.status_code}: {res.get_json()}"
data = res.get_json()
print("   Student Login OK! Name:", data["user"]["full_name"], "Student ID:", data["user"]["student_id"], flush=True)

# 2. Test Seeded Recruiter Login (Bob)
print("2. Testing Recruiter Login (Bob)...", flush=True)
res = client.post('/auth/login', json={
    "email": "bob@techcorp.com",
    "password": "Recruiter@123",
    "role": "Recruiter"
})
assert res.status_code == 200, f"Expected 200, got {res.status_code}: {res.get_json()}"
data = res.get_json()
print("   Recruiter Login OK! Name:", data["user"]["full_name"], "Company:", data["user"]["company"], flush=True)

# 3. Test Wrong Password
print("3. Testing Wrong Password...", flush=True)
res = client.post('/auth/login', json={
    "email": "alice@example.com",
    "password": "WrongPassword!",
    "role": "Student"
})
assert res.status_code == 401
print("   Wrong password correctly rejected (401).", flush=True)

# 4. Test Student Register
print("4. Testing New Student Registration...", flush=True)
test_email = "student_test_1@example.com"
res = client.post('/auth/register', json={
    "full_name": "Test Student",
    "email": test_email,
    "phone": "9876543211",
    "college": "Oxford University",
    "degree": "BSc Data Science",
    "password": "Password123!",
    "confirm_password": "Password123!",
    "role": "Student"
})
assert res.status_code in (201, 409), f"Got {res.status_code}: {res.get_json()}"
print("   Student register OK:", res.get_json().get("message", res.get_json().get("error")), flush=True)

# 5. Test Duplicate Email Prevention
print("5. Testing Duplicate Email Prevention...", flush=True)
res = client.post('/auth/register', json={
    "full_name": "Duplicate Student",
    "email": test_email,
    "phone": "9876543211",
    "college": "Oxford University",
    "degree": "BSc Data Science",
    "password": "Password123!",
    "confirm_password": "Password123!",
    "role": "Student"
})
assert res.status_code == 409
print("   Duplicate email correctly blocked (409 Conflict).", flush=True)

# 6. Test Recruiter Register
print("6. Testing Recruiter Registration...", flush=True)
recruiter_email = "recruiter_test_1@company.com"
res = client.post('/auth/register', json={
    "full_name": "Test Recruiter",
    "company": "Apex Technologies",
    "email": recruiter_email,
    "phone": "9876543212",
    "designation": "Talent Acquisition Lead",
    "password": "RecruiterPass123!",
    "confirm_password": "RecruiterPass123!",
    "role": "Recruiter"
})
assert res.status_code in (201, 409)
print("   Recruiter register OK:", res.get_json().get("message", res.get_json().get("error")), flush=True)

# 7. Test Password Reset
print("7. Testing Password Reset...", flush=True)
res = client.post('/auth/reset_password', json={
    "email": test_email,
    "phone": "9876543211",
    "role": "Student",
    "new_password": "NewSecretPassword123!",
    "confirm_password": "NewSecretPassword123!"
})
assert res.status_code == 200, f"Got {res.status_code}: {res.get_json()}"
print("   Password reset OK:", res.get_json()["message"], flush=True)

# 8. Test Login With New Password
print("8. Testing Login with New Password...", flush=True)
res = client.post('/auth/login', json={
    "email": test_email,
    "password": "NewSecretPassword123!",
    "role": "Student"
})
assert res.status_code == 200
print("   Login with new password OK!", flush=True)

print("=== ALL AUTHENTICATION BACKEND TESTS PASSED SUCCESSFULLY! ===", flush=True)
