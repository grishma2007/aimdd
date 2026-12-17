import streamlit as st
import sys
import os
import json

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import utils.api_client as api

st.set_page_config(page_title="Skill Recommendations · CareerAI", page_icon="💡", layout="wide")

# ── Page CSS ──────────────────────────────────────────────────────────────────
st.markdown("""
<style>
.rec-page { max-width: 960px; margin: 0 auto; padding-bottom: 3rem; }

.rec-header {
    text-align: center;
    padding: 1.2rem 0 .8rem;
}
.rec-header h1 { font-size: 2.0rem; font-weight: 800; color: #334155; margin: 0; }
.rec-header p  { color: #555; font-size: .95rem; margin: .3rem 0 0; }

.rec-card {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 14px;
    padding: 1.3rem 1.6rem;
    margin-bottom: 1.2rem;
    box-shadow: 0 1px 4px rgba(0,0,0,0.04);
}
.rec-section-title {
    font-size: 1rem;
    font-weight: 700;
    color: #1e293b;
    margin: 0 0 1rem;
    padding-bottom: .6rem;
    border-bottom: 1px solid #f1f5f9;
}

/* Skill chip colors — solid, no gradients */
.chip-have    { background: #dcfce7; color: #166534; }
.chip-miss    { background: #fee2e2; color: #991b1b; }
.chip-rec     { background: #e0f2fe; color: #075985; }
.chip-goal    { background: #fce7f3; color: #9d286b; }

.chip {
    display: inline-block;
    padding: 4px 12px;
    border-radius: 20px;
    font-size: .78rem;
    font-weight: 600;
    margin: 3px 4px 3px 0;
}

.chip-container { display: flex; flex-wrap: wrap; gap: 4px; margin-top: .3rem; }

.rec-item {
    display: flex;
    align-items: flex-start;
    gap: .9rem;
    background: #f8fafc;
    border-left: 3px solid #3b82f6;
    border-radius: 8px;
    padding: 10px 14px;
    margin-bottom: 8px;
    font-size: .88rem;
    color: #1e293b;
}
.rec-icon { font-size: 1.2rem; flex-shrink: 0; }
.rec-name { font-weight: 700; color: #1e3a8a; }
.rec-why  { color: #64748b; font-size: .78rem; margin-top: 2px; }

.empty-hint { color: #94a3b8; font-style: italic; font-size: .85rem; }

.stat-row {
    display: flex;
    gap: 1rem;
    flex-wrap: wrap;
    margin-bottom: 1rem;
}
.stat-box {
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 10px;
    padding: .7rem 1.1rem;
    text-align: center;
    min-width: 90px;
}
.stat-num { font-size: 1.5rem; font-weight: 800; }
.stat-lbl { font-size: .7rem; color: #64748b; margin-top: 2px; }

.source-badge {
    display: inline-block;
    font-size: .72rem;
    font-weight: 600;
    padding: 2px 8px;
    border-radius: 10px;
    margin-left: 6px;
    background: #e8edff;
    color: #334a9b;
    vertical-align: middle;
}
</style>
""", unsafe_allow_html=True)

# ── Auth guard ────────────────────────────────────────────────────────────────
if not st.session_state.get('logged_in') or st.session_state.get('role') != 'Student':
    st.warning("⚠️ Access Denied: Please sign in as a Student to access this page.")
    st.stop()

student_id  = st.session_state.get('student_id')
career_goal = st.session_state.get('career_goal', '')


# ── Helper: normalise for case-insensitive comparison ─────────────────────────
def norm(s):
    return str(s).strip().lower() if s else ""


def dedup(lst):
    seen, out = set(), []
    for item in lst:
        k = norm(item)
        if k and k not in seen:
            seen.add(k)
            out.append(item)
    return out


# ── Skill source labels for CAREER GOAL → required skills mapping ─────────────
# Simple keyword → skills mapping used to derive goal-based requirements.
GOAL_SKILLS_MAP = {
    "data scientist":        ["Python", "Machine Learning", "Pandas", "NumPy", "SQL",
                              "Statistics", "Scikit-learn", "TensorFlow", "Data Visualization", "Tableau"],
    "data analyst":          ["SQL", "Excel", "Python", "Tableau", "Power BI",
                              "Statistics", "Pandas", "Data Visualization"],
    "web developer":         ["HTML", "CSS", "JavaScript", "React", "Node.js",
                              "REST API", "Git", "MongoDB", "SQL"],
    "full stack developer":  ["HTML", "CSS", "JavaScript", "React", "Node.js",
                              "Python", "Django", "SQL", "MongoDB", "Docker", "Git"],
    "frontend developer":    ["HTML", "CSS", "JavaScript", "React", "Vue.js",
                              "TypeScript", "Git", "Figma"],
    "backend developer":     ["Python", "Django", "Flask", "Node.js", "SQL",
                              "REST API", "Docker", "Git", "MongoDB"],
    "machine learning engineer": ["Python", "Machine Learning", "TensorFlow", "PyTorch",
                                  "Scikit-learn", "Deep Learning", "NumPy", "Pandas",
                                  "SQL", "Docker", "MLflow"],
    "ai engineer":           ["Python", "TensorFlow", "PyTorch", "Deep Learning",
                              "Natural Language Processing", "Computer Vision",
                              "Machine Learning", "Docker", "FastAPI"],
    "cloud engineer":        ["AWS", "Azure", "GCP", "Docker", "Kubernetes",
                              "Terraform", "Linux", "Python", "CI/CD"],
    "devops engineer":       ["Docker", "Kubernetes", "CI/CD", "Linux", "Python",
                              "Terraform", "AWS", "Git", "Jenkins"],
    "cybersecurity analyst": ["Network Security", "Linux", "Python", "Penetration Testing",
                              "SIEM", "Firewalls", "Cryptography", "Risk Assessment"],
    "mobile developer":      ["Android", "iOS", "Flutter", "React Native", "Kotlin",
                              "Swift", "Java", "Git"],
    "android developer":     ["Android", "Kotlin", "Java", "XML", "Jetpack Compose",
                              "Firebase", "REST API", "Git"],
    "software engineer":     ["Data Structures", "Algorithms", "Python", "Java", "C++",
                              "SQL", "Git", "System Design", "REST API"],
    "ui/ux designer":        ["Figma", "Adobe XD", "Prototyping", "User Research",
                              "Wireframing", "CSS", "HTML"],
    "product manager":       ["Product Strategy", "Agile", "Jira", "Data Analysis",
                              "SQL", "Communication", "Roadmapping"],
}


def get_goal_skills(goal: str) -> list:
    """Return required skills for a career goal using keyword matching."""
    if not goal:
        return []
    g = norm(goal)
    for key, skills in GOAL_SKILLS_MAP.items():
        if key in g or g in key:
            return skills
    return []


# ── Fetch profile + resume data ───────────────────────────────────────────────
st.markdown('<div class="rec-page">', unsafe_allow_html=True)
st.markdown(
    "<div class='rec-header'><h1>💡 Skill Recommendations</h1>"
    "<p>Personalised next steps based on your resume and career goal</p></div>",
    unsafe_allow_html=True
)

profile      = {}
resume_data  = {}
raw_resume   = {}
skills_source = "profile"   # 'resume' | 'profile' | 'session'

with st.spinner("Fetching your skills and resume..."):
    if student_id:
        p_res = api.get_student(student_id)
        if isinstance(p_res, dict) and "error" not in p_res:
            profile = p_res
            career_goal = profile.get('career_goal') or career_goal

        # Session state is checked first — always reflects the most recent save
        local_result = st.session_state.get("_resume_analysis_local")
        local_meta   = st.session_state.get("_resume_analysis_meta", {})

        if isinstance(local_result, dict) and local_result:
            resume_data = local_result
        else:
            # Fall back to database via API
            r_res = api.get_resume_analysis(student_id)
            if isinstance(r_res, dict) and "error" not in r_res and r_res:
                raw_resume = r_res
                raw_json   = r_res.get("raw_json") or r_res.get("result")
                if isinstance(raw_json, str):
                    try:
                        resume_data = json.loads(raw_json)
                    except Exception:
                        resume_data = {}
                elif isinstance(raw_json, dict):
                    resume_data = raw_json

# ── Build skill sets ──────────────────────────────────────────────────────────
# Resume skills (primary when available)
resume_tech = resume_data.get('tech_skills', [])
resume_soft = resume_data.get('soft_skills', [])
resume_skills_all = dedup(resume_tech + resume_soft)

# Profile / session skills
profile_skills = profile.get('skills') or st.session_state.get('student_skills', [])
if isinstance(profile_skills, str):
    profile_skills = [s.strip() for s in profile_skills.split(',') if s.strip()]
profile_skills = dedup(profile_skills)

# Combined known skills (resume is primary, profile fills gaps)
if resume_skills_all:
    known_tech  = dedup(resume_tech)
    known_soft  = dedup(resume_soft)
    known_all   = dedup(resume_skills_all)
    skills_source = "resume"
elif profile_skills:
    known_tech  = dedup(profile_skills)
    known_soft  = []
    known_all   = known_tech
    skills_source = "profile"
else:
    known_tech  = []
    known_soft  = []
    known_all   = []
    skills_source = "none"

# ── Goal-based required skills ────────────────────────────────────────────────
goal_skills    = get_goal_skills(career_goal)
known_norm_set = {norm(s) for s in known_all}

# Missing skills = goal skills not already known
missing_skills = [
    s for s in goal_skills
    if norm(s) not in known_norm_set
]

# ── Association-rule recommendations (from backend ML model) ─────────────────
assoc_recs = []
if known_all:
    res = api.recommend_skills(known_all)
    if isinstance(res, dict) and "recommended_skills" in res:
        raw_recs = res["recommended_skills"]
        # Filter out skills already known
        assoc_recs = [
            r for r in raw_recs
            if norm(r) not in known_norm_set
        ]
        assoc_recs = dedup(assoc_recs)

# ── UI ────────────────────────────────────────────────────────────────────────

# ── Status summary ────────────────────────────────────────────────────────────
source_label = {
    "resume":  "📄 Resume",
    "profile": "🧑 Profile",
    "session": "💾 Session",
    "none":    "—",
}.get(skills_source, "—")

st.markdown(
    f"<div class='rec-card'>"
    f"<div class='rec-section-title'>📋 Skill Overview</div>"
    f"<div class='stat-row'>"
    f"<div class='stat-box'><div class='stat-num' style='color:#166534;'>{len(known_tech)}</div>"
    f"<div class='stat-lbl'>Technical Skills</div></div>"
    f"<div class='stat-box'><div class='stat-num' style='color:#9d286b;'>{len(known_soft)}</div>"
    f"<div class='stat-lbl'>Soft Skills</div></div>"
    f"<div class='stat-box'><div class='stat-num' style='color:#991b1b;'>{len(missing_skills)}</div>"
    f"<div class='stat-lbl'>Missing for Goal</div></div>"
    f"<div class='stat-box'><div class='stat-num' style='color:#075985;'>{len(assoc_recs)}</div>"
    f"<div class='stat-lbl'>AI Suggestions</div></div>"
    f"</div>"
    f"<div style='font-size:.82rem;color:#64748b;'>Skills sourced from: "
    f"<strong>{source_label}</strong>"
    f"{'&nbsp;&nbsp;|&nbsp;&nbsp;Career Goal: <strong>' + career_goal + '</strong>' if career_goal else ''}"
    f"</div>"
    f"</div>",
    unsafe_allow_html=True
)

if skills_source == "none":
    st.warning("No skills found. Please save your Student Profile or analyse your resume first.")
    c1, c2 = st.columns(2)
    with c1:
        if st.button("👤 Update Profile"):
            st.switch_page("pages/1_Student_Profile.py")
    with c2:
        if st.button("📄 Analyse Resume"):
            st.switch_page("pages/2_Resume_Analysis.py")
    st.stop()

# ── Two columns: left = what you have, right = what to learn ─────────────────
left_col, right_col = st.columns([1, 1], gap="medium")

with left_col:
    # Current Technical Skills
    if known_tech:
        chips = "".join(f"<span class='chip chip-have'>{s}</span>" for s in known_tech)
        body  = f"<div class='chip-container'>{chips}</div>"
    else:
        body  = "<span class='empty-hint'>No technical skills on file.</span>"
    st.markdown(
        f"<div class='rec-card'><div class='rec-section-title'>✅ Your Technical Skills</div>{body}</div>",
        unsafe_allow_html=True
    )

    # Current Soft Skills
    if known_soft:
        chips = "".join(f"<span class='chip chip-have'>{s}</span>" for s in known_soft)
        body  = f"<div class='chip-container'>{chips}</div>"
    else:
        body  = "<span class='empty-hint'>No soft skills detected in resume yet.</span>"
    st.markdown(
        f"<div class='rec-card'><div class='rec-section-title'>🤝 Your Soft Skills</div>{body}</div>",
        unsafe_allow_html=True
    )

with right_col:
    # Missing skills for career goal
    if career_goal and goal_skills:
        if missing_skills:
            items = "".join(
                f"<div class='rec-item'>"
                f"<div class='rec-icon'>📌</div>"
                f"<div><div class='rec-name'>{s}</div>"
                f"<div class='rec-why'>Required for {career_goal}</div></div>"
                f"</div>"
                for s in missing_skills
            )
        else:
            items = (
                "<div style='color:#166534;font-weight:600;'>"
                "🎉 You already have all the key skills for your career goal!</div>"
            )
        st.markdown(
            f"<div class='rec-card'>"
            f"<div class='rec-section-title'>🎯 Missing Skills for <em>{career_goal}</em></div>"
            f"{items}</div>",
            unsafe_allow_html=True
        )
    elif not career_goal:
        st.markdown(
            "<div class='rec-card'><div class='rec-section-title'>🎯 Goal-Based Gaps</div>"
            "<span class='empty-hint'>Set your Career Goal in Student Profile to see targeted skill gaps.</span>"
            "</div>",
            unsafe_allow_html=True
        )
    else:
        st.markdown(
            "<div class='rec-card'><div class='rec-section-title'>🎯 Goal-Based Gaps</div>"
            "<span class='empty-hint'>Career goal not recognised for skill mapping. Keep exploring!</span>"
            "</div>",
            unsafe_allow_html=True
        )

# ── AI-powered skill recommendations (full width) ─────────────────────────────
st.markdown("---")
st.markdown(
    "<div class='rec-card'>"
    "<div class='rec-section-title'>🤖 AI-Powered Next Steps "
    "<span style='font-size:.78rem;color:#64748b;font-weight:400;'>"
    "(based on what students with similar skills learn next)</span></div>",
    unsafe_allow_html=True
)

if st.button("🔄 Refresh AI Suggestions", key="get_recs"):
    with st.spinner("Finding recommendations..."):
        res = api.recommend_skills(known_all)
        if isinstance(res, dict) and "recommended_skills" in res:
            raw_recs   = res["recommended_skills"]
            assoc_recs = dedup([r for r in raw_recs if norm(r) not in known_norm_set])

if assoc_recs:
    for skill in assoc_recs:
        is_goal_related = any(norm(skill) == norm(g) for g in goal_skills)
        tag = " ⭐ Matches your goal!" if is_goal_related else ""
        st.markdown(
            f"<div class='rec-item'>"
            f"<div class='rec-icon'>💡</div>"
            f"<div><div class='rec-name'>{skill}{tag}</div>"
            f"<div class='rec-why'>Students with your skills often learn this next</div></div>"
            f"</div>",
            unsafe_allow_html=True
        )
elif skills_source != "none":
    st.info("No strong AI suggestions yet — keep adding skills and re-analyse your resume!")

st.markdown("</div>", unsafe_allow_html=True)

# ── Quick links ───────────────────────────────────────────────────────────────
st.markdown("---")
c1, c2, c3 = st.columns(3)
with c1:
    if st.button("📄 Analyse My Resume", use_container_width=True):
        st.switch_page("pages/2_Resume_Analysis.py")
with c2:
    if st.button("👤 Update Profile", use_container_width=True):
        st.switch_page("pages/1_Student_Profile.py")
with c3:
    if st.button("🧑‍💼 My Account", use_container_width=True):
        st.switch_page("pages/12_My_Account.py")

st.markdown('</div>', unsafe_allow_html=True)
