import streamlit as st
import os

# Root page configuration
st.set_page_config(
    page_title="CareerAI",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Initialize session state globally
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False
if 'role' not in st.session_state:
    st.session_state['role'] = 'Student'
if 'student_id' not in st.session_state:
    st.session_state['student_id'] = None
if 'recruiter_id' not in st.session_state:
    st.session_state['recruiter_id'] = None
if 'student_skills' not in st.session_state:
    st.session_state['student_skills'] = []
if 'cgpa' not in st.session_state:
    st.session_state['cgpa'] = 0.0

# Define page objects
auth_page = st.Page("pages/0_Auth.py", title="Sign In & Register", icon="🔐", default=True)

student_profile = st.Page("pages/1_Student_Profile.py", title="Student Profile", icon="👤", default=True)
career_prediction = st.Page("pages/3_Career_Prediction.py", title="Career Recommendation", icon="🎯")
job_opportunities = st.Page("pages/11_Job_Opportunities.py", title="Job Opportunities", icon="💼")
resume_analysis = st.Page("pages/2_Resume_Analysis.py", title="Resume Analysis", icon="📄")
my_account = st.Page("pages/12_My_Account.py", title="My Account", icon="🧑‍💼")
academic_risk = st.Page("pages/4_Academic_Risk.py", title="Academic Risk", icon="⚠️")
recommendations = st.Page("pages/5_Recommendations.py", title="Recommendations", icon="💡")

recruiter_dashboard = st.Page("pages/10_Recruiter_Dashboard.py", title="Dashboard", icon="📈", default=True)
recruiter_profile = st.Page("pages/7_Recruiter_Profile.py", title="Company Profile", icon="🏢")
post_job = st.Page("pages/8_Post_Job.py", title="Post Job", icon="📝")
candidate_ranking = st.Page("pages/9_Candidate_Ranking.py", title="Candidate Ranking", icon="🏆")

# Navigation setup based on authentication state
if not st.session_state.get('logged_in', False):
    # Hide sidebar completely on authentication page
    pg = st.navigation([auth_page], position="hidden")
else:
    # Sidebar user profile card and logout
    st.sidebar.title("Career Platform")
    role = st.session_state.get('role', 'Student')
    
    if role == 'Student':
        st.sidebar.markdown(f"""
        <div style="background-color: #f1f5f9; padding: 0.85rem; border-radius: 10px; margin-bottom: 1rem; border: 1px solid #e2e8f0;">
            <div style="font-size: 0.75rem; text-transform: uppercase; color: #3b82f6; font-weight: 700; letter-spacing: 0.05em;">🎓 Student Account</div>
            <div style="font-weight: 600; font-size: 1.05rem; color: #1e293b; margin-top: 0.2rem;">{st.session_state.get('name', 'Student')}</div>
            <div style="font-size: 0.82rem; color: #64748b;">{st.session_state.get('email', '')}</div>
            <div style="font-size: 0.78rem; color: #475569; margin-top: 0.25rem;">ID: #{st.session_state.get('student_id', 'N/A')} | CGPA: {st.session_state.get('cgpa', 8.0)}</div>
        </div>
        """, unsafe_allow_html=True)
        
        if st.sidebar.button("🚪 Log Out", key="student_logout_btn", use_container_width=True):
            st.session_state.clear()
            st.session_state['logged_in'] = False
            st.session_state['auth_selected_role'] = None
            st.rerun()
            
        pg = st.navigation([student_profile, resume_analysis, academic_risk, recommendations, career_prediction, my_account, job_opportunities])
        
    else:
        st.sidebar.markdown(f"""
        <div style="background-color: #f1f5f9; padding: 0.85rem; border-radius: 10px; margin-bottom: 1rem; border: 1px solid #e2e8f0;">
            <div style="font-size: 0.75rem; text-transform: uppercase; color: #10b981; font-weight: 700; letter-spacing: 0.05em;">🏢 Recruiter Account</div>
            <div style="font-weight: 600; font-size: 1.05rem; color: #1e293b; margin-top: 0.2rem;">{st.session_state.get('recruiter_name', 'Recruiter')}</div>
            <div style="font-size: 0.82rem; color: #64748b;">{st.session_state.get('recruiter_email', '')}</div>
            <div style="font-size: 0.78rem; color: #475569; margin-top: 0.25rem;">{st.session_state.get('company', '')} • {st.session_state.get('designation', 'Recruiter')}</div>
        </div>
        """, unsafe_allow_html=True)
        
        if st.sidebar.button("🚪 Log Out", key="recruiter_logout_btn", use_container_width=True):
            st.session_state.clear()
            st.session_state['logged_in'] = False
            st.session_state['auth_selected_role'] = None
            st.rerun()
            
        pg = st.navigation([recruiter_dashboard, recruiter_profile, post_job, candidate_ranking])

pg.run()
