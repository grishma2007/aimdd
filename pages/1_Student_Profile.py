import streamlit as st
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import utils.api_client as api

st.title("👤 Student Profile")

if not st.session_state.get('logged_in') or st.session_state.get('role') != 'Student':
    st.warning("⚠️ Access Denied: Please sign in as a Student to access this page.")
    st.stop()

student_id = st.session_state.get('student_id')

# Helper to read skills
def get_master_skills():
    try:
        with open('data/skills_master.csv', 'r') as f:
            return [s.strip() for s in f.read().split(',')]
    except:
        return ["Python", "Java", "SQL", "React", "AWS", "Pandas", "Machine Learning",
                "Node.js", "MongoDB", "Docker", "Git", "Django", "Flask", "TensorFlow"]

master_skills = get_master_skills()

st.markdown("""
<style>
.profile-info-box {
    background: #f1f5f9;
    border: 1px solid #e2e8f0;
    border-radius: 10px;
    padding: 0.9rem 1.2rem;
    margin-bottom: 1rem;
    font-size: 0.9rem;
    color: #334155;
}
</style>
""", unsafe_allow_html=True)

if student_id:
    st.markdown(
        f"<div class='profile-info-box'>✅ Editing profile for <strong>{st.session_state.get('name', 'your account')}</strong> "
        f"(Student ID: <strong>{student_id}</strong>)</div>",
        unsafe_allow_html=True
    )
else:
    st.info("Fill in your details below and save to create your profile.")

st.write("### Personal & Academic Details")

name = st.text_input("Full Name *", value=st.session_state.get('name', ''))
email = st.text_input("Email Address *", value=st.session_state.get('email', ''))
phone = st.text_input("Phone Number", value=st.session_state.get('phone', ''))
college = st.text_input("College / University", value=st.session_state.get('college', ''))

branch_options = ["Computer Science", "IT", "Electronics", "Mechanical", "Commerce", "Arts", "BBA", "Other"]
saved_branch = st.session_state.get('branch', 'Computer Science')

if saved_branch in branch_options:
    branch_index = branch_options.index(saved_branch)
    other_val = ""
else:
    branch_index = branch_options.index("Other")
    other_val = saved_branch

selected_branch = st.selectbox("Branch", branch_options, index=branch_index)
if selected_branch == "Other":
    branch = st.text_input("Please specify your branch", value=other_val)
else:
    branch = selected_branch

cgpa = st.slider("CGPA", 0.0, 10.0, float(st.session_state.get('cgpa', 8.0)), 0.1)
attendance = st.slider("Attendance %", 0, 100, int(st.session_state.get('attendance', 80)))

saved_year = st.session_state.get('year', 1)
year_options = [1, 2, 3, 4]
year_index = year_options.index(saved_year) if saved_year in year_options else 0
year = st.selectbox("Year of Study", year_options, index=year_index)

career_goal = st.text_input("Career Goal (e.g., Data Scientist)", value=st.session_state.get('career_goal', ''))

st.write("### Skills")
saved_skills = st.session_state.get('student_skills', [])

default_multi = [s for s in saved_skills if s in master_skills]
default_custom = [s for s in saved_skills if s not in master_skills]

if default_custom and "Other" not in master_skills:
    master_skills.append("Other")

if default_custom and "Other" not in default_multi:
    default_multi.append("Other")

selected_skills = st.multiselect(
    "Select your skills",
    options=master_skills,
    default=default_multi
)
custom_skills = ""
if "Other" in selected_skills:
    custom_skills = st.text_input("Enter your custom skills (comma-separated)", value=", ".join(default_custom))

col1, col2 = st.columns([1, 1])
with col1:
    submitted = st.button("💾 Save Profile", type="primary", use_container_width=True)

if submitted:
    if name and email:
        final_skills = [s for s in selected_skills if s != "Other"]
        if custom_skills:
            final_skills.extend([s.strip() for s in custom_skills.split(",") if s.strip()])

        # Update session state
        st.session_state['name'] = name
        st.session_state['email'] = email
        st.session_state['phone'] = phone
        st.session_state['college'] = college
        st.session_state['branch'] = branch
        st.session_state['year'] = year
        st.session_state['attendance'] = attendance
        st.session_state['career_goal'] = career_goal
        st.session_state['student_skills'] = final_skills
        st.session_state['cgpa'] = cgpa

        data = {
            "name": name, "email": email, "branch": branch,
            "cgpa": cgpa, "attendance": attendance,
            "year": year, "career_goal": career_goal,
            "skills": final_skills, "phone": phone,
            "college": college
        }

        if student_id:
            # Update existing profile
            res = api.update_student(student_id, data)
        else:
            # Create new profile
            res = api.create_student(data)

        if "error" in res:
            # Fallback: also try create if update fails
            if student_id:
                st.warning(f"API update note: {res['error']}. Profile saved locally.")
                st.success("✅ Profile details updated!")
            else:
                st.error(res["error"])
        else:
            new_id = res.get('student_id', student_id)
            if new_id:
                st.session_state['student_id'] = new_id
            st.success(f"✅ Profile saved successfully!")
    else:
        st.error("⚠️ Full Name and Email are required.")

st.write("---")

if student_id:
    with st.expander("⚠️ Danger Zone — Delete Profile"):
        st.warning("This action is permanent and will delete your profile and all applications.")
        if st.button("🗑️ Delete My Profile", type="primary"):
            res = api.delete_student(student_id)
            if "error" in res:
                st.error(res["error"])
            else:
                st.success("Profile deleted.")
                for key in list(st.session_state.keys()):
                    if key != 'role':
                        del st.session_state[key]
                import time
                time.sleep(1)
                st.rerun()
