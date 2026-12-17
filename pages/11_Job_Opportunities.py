import streamlit as st
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import utils.api_client as api

st.title("💼 Job Opportunities")

if not st.session_state.get('logged_in') or st.session_state.get('role') != 'Student':
    st.warning("⚠️ Access Denied: Please sign in as a Student to access this page.")
    st.stop()

skills = st.session_state.get('student_skills', [])
cgpa = st.session_state.get('cgpa', 0.0)
student_id = st.session_state.get('student_id')

st.markdown("""
<style>
.job-card {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    padding: 1.1rem 1.3rem;
    margin-bottom: 0.8rem;
    box-shadow: 0 1px 4px rgba(0,0,0,0.05);
}
.job-title {
    font-size: 1.05rem;
    font-weight: 700;
    color: #1e3a5f;
    margin-bottom: 0.3rem;
}
.job-score {
    display: inline-block;
    background: #dbeafe;
    color: #1d4ed8;
    border-radius: 20px;
    padding: 2px 10px;
    font-size: 0.8rem;
    font-weight: 600;
    margin-bottom: 0.5rem;
}
.job-skills {
    font-size: 0.84rem;
    color: #475569;
}
</style>
""", unsafe_allow_html=True)

if not skills:
    st.info("📋 Update your **Student Profile** with your skills to see personalised job matches.")
    if st.button("Go to Profile"):
        st.switch_page("pages/1_Student_Profile.py")
else:
    st.markdown(f"**Your Skills:** {', '.join(skills[:8])}{'...' if len(skills) > 8 else ''}")
    st.markdown(f"**CGPA:** {cgpa}")

    col_refresh, col_space = st.columns([1, 3])
    with col_refresh:
        refresh = st.button("🔄 Find Jobs", type="primary", use_container_width=True)

    if "job_matches" not in st.session_state:
        st.session_state["job_matches"] = []

    if refresh or not st.session_state["job_matches"]:
        with st.spinner("🔍 Finding the best jobs for you..."):
            res = api.match_jobs(skills, cgpa)
            if "error" in res:
                st.error(f"Could not fetch jobs: {res['error']}")
                st.session_state["job_matches"] = []
            else:
                st.session_state["job_matches"] = res.get("matches", [])

    matches = st.session_state["job_matches"]

    if not matches:
        st.info("No matching jobs found right now. Try updating your skills or check back later.")
    else:
        st.markdown(f"### 🎯 {len(matches)} Job Match{'es' if len(matches) != 1 else ''} Found")

        for m in matches:
            score = m.get('match_score', 0)
            score_color = "#16a34a" if score >= 70 else "#d97706" if score >= 40 else "#dc2626"
            with st.expander(f"🏢 {m.get('title', 'Job')} — {score}% Match"):
                col_a, col_b = st.columns([3, 1])
                with col_a:
                    req = m.get('required_skills', '')
                    st.markdown(f"**Required Skills:** {req}")
                with col_b:
                    st.markdown(
                        f"<div style='text-align:center;font-size:1.5rem;font-weight:800;color:{score_color};'>{score}%</div>"
                        f"<div style='text-align:center;font-size:0.75rem;color:#64748b;'>Match Score</div>",
                        unsafe_allow_html=True
                    )
                if student_id:
                    if st.button("✅ Apply Now", key=f"apply_{m.get('job_id')}"):
                        apply_res = api.apply_job(student_id, m.get('job_id'), score)
                        if "error" in apply_res:
                            st.error(apply_res["error"])
                        else:
                            st.success("🎉 Successfully applied!")
                else:
                    st.warning("⚠️ Save your profile first to apply for jobs.")
