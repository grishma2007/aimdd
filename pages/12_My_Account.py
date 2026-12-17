import streamlit as st
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import utils.api_client as api
import json

st.set_page_config(page_title="My Account · CareerAI", page_icon="🧑‍💼", layout="wide")

# ── Page CSS ──────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* Page base */
.ma-page { max-width: 960px; margin: 0 auto; padding-bottom: 3rem; }

/* Header card */
.ma-header {
    display: flex;
    align-items: center;
    gap: 1.4rem;
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 16px;
    padding: 1.5rem 2rem;
    margin-bottom: 1.5rem;
    box-shadow: 0 2px 8px rgba(0,0,0,0.05);
}
.ma-avatar {
    width: 72px; height: 72px;
    border-radius: 50%;
    background: #3b82f6;
    color: #ffffff;
    font-size: 1.9rem;
    font-weight: 700;
    display: flex; align-items: center; justify-content: center;
    flex-shrink: 0;
}
.ma-name { font-size: 1.4rem; font-weight: 700; color: #1e293b; margin: 0; }
.ma-email { font-size: 0.9rem; color: #64748b; margin: 2px 0 0; }
.ma-id { font-size: 0.8rem; color: #94a3b8; margin-top: 2px; }

/* Section cards */
.ma-card {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 14px;
    padding: 1.3rem 1.6rem;
    margin-bottom: 1.2rem;
    box-shadow: 0 1px 4px rgba(0,0,0,0.04);
}
.ma-section-title {
    font-size: 1rem;
    font-weight: 700;
    color: #1e293b;
    margin: 0 0 1rem;
    padding-bottom: 0.6rem;
    border-bottom: 1px solid #f1f5f9;
}
.ma-row {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    padding: 0.4rem 0;
    border-bottom: 1px solid #f8fafc;
    font-size: 0.88rem;
}
.ma-row:last-child { border-bottom: none; }
.ma-label { color: #64748b; font-weight: 500; min-width: 140px; }
.ma-value { color: #1e293b; font-weight: 600; text-align: right; }

/* Skill badges – solid colors, no gradients */
.badge-container { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 0.3rem; }
.badge {
    padding: 4px 12px;
    border-radius: 20px;
    font-size: 0.78rem;
    font-weight: 600;
}
.badge-tech  { background: #e8edff; color: #334a9b; }
.badge-soft  { background: #fce7f3; color: #9d286b; }
.badge-other { background: #dcfce7; color: #166534; }
.badge-cert  { background: #e0f2fe; color: #075985; }

/* Resume overview sub-cards */
.ra-entry {
    background: #f8fafc;
    border-left: 3px solid #667eea;
    border-radius: 8px;
    padding: 8px 12px;
    margin-bottom: 7px;
    font-size: 0.85rem;
    color: #334155;
}
.ra-exp-card {
    background: #fff5fc;
    border-left: 3px solid #d66bc5;
    border-radius: 8px;
    padding: 9px 12px;
    margin-bottom: 7px;
}
.ra-exp-title { font-weight: 700; font-size: 0.88rem; color: #a33b91; }
.ra-proj-card {
    background: #f1f8ff;
    border-left: 3px solid #4facfe;
    border-radius: 8px;
    padding: 9px 12px;
    margin-bottom: 7px;
}
.ra-proj-name { font-weight: 700; font-size: 0.88rem; color: #2476b9; }
.ra-proj-desc { font-size: 0.8rem; color: #444; margin-top: 2px; }

.empty-hint {
    color: #94a3b8;
    font-style: italic;
    font-size: 0.85rem;
    padding: 0.5rem 0;
}
.score-pill {
    display: inline-block;
    background: #dbeafe;
    color: #1d4ed8;
    border-radius: 20px;
    padding: 3px 14px;
    font-weight: 700;
    font-size: 1rem;
}
</style>
""", unsafe_allow_html=True)


# ── Auth guard ────────────────────────────────────────────────────────────────
if not st.session_state.get('logged_in') or st.session_state.get('role') != 'Student':
    st.warning("⚠️ Please sign in as a Student to view this page.")
    st.stop()

student_id = st.session_state.get('student_id')


# ── Helper: normalise string for dedup comparison ─────────────────────────────
def norm(s):
    return str(s).strip().lower() if s else ""


def merge_unique(list_a, list_b):
    """Case-insensitive dedup merge; list_a is primary (preserves its casing)."""
    seen = set()
    result = []
    for item in list_a:
        key = norm(item)
        if key and key not in seen:
            seen.add(key)
            result.append(item)
    for item in list_b:
        key = norm(item)
        if key and key not in seen:
            seen.add(key)
            result.append(item)
    return result


# ── Fetch data ────────────────────────────────────────────────────────────────
profile = {}
resume_data = {}
raw_resume = {}

if student_id:
    with st.spinner("Loading your account..."):
        # 1. Student profile
        profile_res = api.get_student(student_id)
        if isinstance(profile_res, dict) and "error" not in profile_res:
            profile = profile_res

        # 2. Resume data — session state is checked first (most recent save),
        #    then fall back to the database via API.
        local_result = st.session_state.get("_resume_analysis_local")
        local_meta   = st.session_state.get("_resume_analysis_meta", {})

        if isinstance(local_result, dict) and local_result:
            # Use in-session data immediately — always up-to-date after a save
            resume_data = local_result
            raw_resume  = {
                "resume_name":   local_meta.get("resume_name", ""),
                "skill_score":   local_meta.get("skill_score"),
                "word_count":    local_meta.get("word_count"),
                "contact_name":  local_result.get("contact", {}).get("name", ""),
                "contact_email": local_result.get("contact", {}).get("email", ""),
                "contact_phone": local_result.get("contact", {}).get("phone", ""),
                "contact_github":  local_result.get("contact", {}).get("github", ""),
                "contact_linkedin": local_result.get("contact", {}).get("linkedin", ""),
            }
        else:
            # Fetch from database
            resume_res = api.get_resume_analysis(student_id)
            if isinstance(resume_res, dict) and "error" not in resume_res and resume_res:
                raw_resume = resume_res
                raw_json   = resume_res.get("raw_json") or resume_res.get("result")
                if isinstance(raw_json, str):
                    try:
                        resume_data = json.loads(raw_json)
                    except Exception:
                        resume_data = {}
                elif isinstance(raw_json, dict):
                    resume_data = raw_json

# Fall back to session state for profile fields
def pget(key, fallback=""):
    return profile.get(key) or st.session_state.get(key, fallback) or fallback


name        = pget('name')
email       = pget('email')
phone       = pget('phone') or resume_data.get('contact', {}).get('phone', '')
college     = pget('college') or resume_data.get('contact', {}).get('company', '')
branch      = pget('branch')
cgpa        = pget('cgpa', 0.0)
attendance  = pget('attendance', 0)
year        = pget('year', '')
career_goal = pget('career_goal')
sid         = pget('student_id') or student_id

# Skills merge (profile is primary)
profile_skills = profile.get('skills') or st.session_state.get('student_skills', [])
if isinstance(profile_skills, str):
    profile_skills = [s.strip() for s in profile_skills.split(',') if s.strip()]

resume_tech  = resume_data.get('tech_skills', [])
resume_soft  = resume_data.get('soft_skills', [])
all_tech     = merge_unique(profile_skills, resume_tech)
all_soft     = merge_unique(resume_soft, [])

# Resume-specific sections
edu_list    = resume_data.get('education', [])
exp_list    = resume_data.get('experience', [])
proj_list   = resume_data.get('projects', [])
cert_list   = resume_data.get('certifications', [])
skill_score = resume_data.get('skill_score', None)
word_count  = resume_data.get('word_count', None)
contact     = resume_data.get('contact', {})
# Also pull scalar fields stored directly on raw_resume row
if not skill_score and raw_resume:
    skill_score = raw_resume.get('skill_score', None)
if not word_count and raw_resume:
    word_count  = raw_resume.get('word_count', None)
if not contact and raw_resume:
    contact = {
        'name':    raw_resume.get('contact_name', ''),
        'email':   raw_resume.get('contact_email', ''),
        'phone':   raw_resume.get('contact_phone', ''),
        'github':  raw_resume.get('contact_github', ''),
        'linkedin':raw_resume.get('contact_linkedin', ''),
    }
resume_name = raw_resume.get('resume_name', '') if raw_resume else ''
resume_updated = raw_resume.get('updated_at', '') if raw_resume else ''

# Initials for avatar
initials = "".join(w[0].upper() for w in str(name).split() if w)[:2] if name else "?"

# ── UI ────────────────────────────────────────────────────────────────────────
st.markdown('<div class="ma-page">', unsafe_allow_html=True)

# ── Header ────────────────────────────────────────────────────────────────────
col_hdr, col_btn = st.columns([4, 1])
with col_hdr:
    st.markdown(
        f"<div class='ma-header'>"
        f"<div class='ma-avatar'>{initials}</div>"
        f"<div>"
        f"<div class='ma-name'>{name or 'Student'}</div>"
        f"<div class='ma-email'>{email or '—'}</div>"
        f"<div class='ma-id'>Student ID: {sid or 'Not saved'}</div>"
        f"</div></div>",
        unsafe_allow_html=True
    )
with col_btn:
    st.markdown("<div style='margin-top:1.5rem;'></div>", unsafe_allow_html=True)
    if st.button("✏️ Edit Profile", use_container_width=True):
        st.switch_page("pages/1_Student_Profile.py")

# ── Two-column layout ─────────────────────────────────────────────────────────
left_col, right_col = st.columns([1, 1], gap="medium")

with left_col:
    # Personal Information
    rows_personal = [
        ("Full Name",    name or "—"),
        ("Email",        email or "—"),
        ("Phone",        phone or "—"),
        ("College",      college or "—"),
    ]
    rows_html = "".join(
        f"<div class='ma-row'><span class='ma-label'>{lbl}</span><span class='ma-value'>{val}</span></div>"
        for lbl, val in rows_personal
    )
    st.markdown(
        f"<div class='ma-card'><div class='ma-section-title'>👤 Personal Information</div>{rows_html}</div>",
        unsafe_allow_html=True
    )

    # Academic Information
    rows_acad = [
        ("Branch",        branch or "—"),
        ("CGPA",          str(cgpa) if cgpa else "—"),
        ("Attendance",    f"{attendance}%" if attendance else "—"),
        ("Year of Study", f"Year {year}" if year else "—"),
        ("Career Goal",   career_goal or "—"),
    ]
    rows_html = "".join(
        f"<div class='ma-row'><span class='ma-label'>{lbl}</span><span class='ma-value'>{val}</span></div>"
        for lbl, val in rows_acad
    )
    st.markdown(
        f"<div class='ma-card'><div class='ma-section-title'>🎓 Academic Information</div>{rows_html}</div>",
        unsafe_allow_html=True
    )

with right_col:
    # Skills
    tech_badges = "".join(f"<span class='badge badge-tech'>{s}</span>" for s in all_tech) if all_tech else "<span class='empty-hint'>No technical skills on file.</span>"
    soft_badges = "".join(f"<span class='badge badge-soft'>{s}</span>" for s in all_soft) if all_soft else "<span class='empty-hint'>No soft skills detected yet.</span>"

    st.markdown(
        f"<div class='ma-card'>"
        f"<div class='ma-section-title'>⚙️ Technical Skills</div>"
        f"<div class='badge-container'>{tech_badges}</div>"
        f"<div class='ma-section-title' style='margin-top:1rem;'>🤝 Soft Skills</div>"
        f"<div class='badge-container'>{soft_badges}</div>"
        f"</div>",
        unsafe_allow_html=True
    )

# ── Resume Overview (full width) ──────────────────────────────────────────────
st.markdown("---")
st.markdown("### 📄 Resume Insights")

if not resume_data:
    st.info("📎 Upload your resume on the **Resume Analysis** page to see detailed insights here.")
    if st.button("📤 Analyse My Resume"):
        st.switch_page("pages/2_Resume_Analysis.py")
else:
    # ── Score + meta row ─────────────────────────────────────────────────────
    score_color = (
        "#43e97b" if (skill_score or 0) >= 70
        else "#f5a623" if (skill_score or 0) >= 40
        else "#f5576c"
    )
    score_label = (
        "🌟 Excellent" if (skill_score or 0) >= 70
        else "✅ Good" if (skill_score or 0) >= 40
        else "⚠️ Needs Improvement"
    )
    score_display = f"{skill_score}%" if skill_score is not None else "—"

    contact_items = ""
    if contact.get('name'):    contact_items += f"🧑 {contact['name']}&nbsp;&nbsp;"
    if contact.get('email'):   contact_items += f"✉️ {contact['email']}&nbsp;&nbsp;"
    if contact.get('phone'):   contact_items += f"📞 {contact['phone']}&nbsp;&nbsp;"
    if contact.get('github'):  contact_items += f"🐙 {contact['github']}&nbsp;&nbsp;"
    if contact.get('linkedin'): contact_items += f"💼 {contact['linkedin']}"

    meta_parts = []
    if resume_name:      meta_parts.append(f"📁 {resume_name}")
    if word_count:       meta_parts.append(f"📝 {word_count} words")
    if resume_updated:   meta_parts.append(f"🕒 Updated: {str(resume_updated)[:16]}")
    meta_str = "&nbsp;&nbsp;|&nbsp;&nbsp;".join(meta_parts) if meta_parts else ""

    # Pre-compute conditional HTML blocks (no backslashes allowed inside f-strings, Python 3.10)
    meta_html    = (f"<div style='font-size:.78rem;color:#94a3b8;margin-top:.5rem;'>{meta_str}</div>"
                    if meta_str else "")
    contact_html = (
        "<div class='ma-section-title' style='margin-top:1rem;'>📬 Contact (from Resume)</div>"
        f"<div style='font-size:.87rem;color:#334155;'>{contact_items}</div>"
        if contact_items else ""
    )

    # Score card
    bar_pct = skill_score if skill_score is not None else 0
    st.markdown(
        f"<div class='ma-card'>"
        f"<div class='ma-section-title'>📊 Skill Match Score</div>"
        f"<div style='display:flex;align-items:center;gap:1.4rem;padding:.3rem 0;'>"
        f"<div>"
        f"<div style='font-size:2.4rem;font-weight:800;line-height:1;color:{score_color};'>{score_display}</div>"
        f"<div style='font-size:.8rem;color:#777;margin-top:4px;'>vs Job Market</div>"
        f"</div>"
        f"<div style='flex:1;'>"
        f"<div style='height:9px;background:#eeeeee;border-radius:9px;overflow:hidden;'>"
        f"<div style='width:{bar_pct}%;height:100%;background:{score_color};border-radius:9px;'></div>"
        f"</div>"
        f"<div style='color:#555;font-size:.83rem;margin-top:5px;'>{score_label}</div>"
        f"</div></div>"
        f"{meta_html}{contact_html}"
        f"</div>",
        unsafe_allow_html=True
    )

    # Education
    if edu_list:
        edu_parts = []
        for e in edu_list:
            years_part = ""
            if e.get('years'):
                years_part = "  <span style='color:#64748b;font-size:.78rem;'>| " + e.get('years', '') + "</span>"
            gpa_part = ""
            if e.get('gpa'):
                gpa_part = "  <span style='color:#64748b;font-size:.78rem;'>GPA: " + str(e.get('gpa', '')) + "</span>"
            edu_parts.append(
                "<div class='ra-entry'>📚 " + e.get('degree', '') + years_part + gpa_part + "</div>"
            )
        edu_html = "".join(edu_parts)
    else:
        edu_html = "<span class='empty-hint'>No education details found in resume.</span>"

    # Experience
    if exp_list:
        exp_html = ""
        for e in exp_list:
            dur = (
                f" <span style='color:#777;font-size:.74rem;'>({e.get('duration', '')})</span>"
                if e.get('duration') else ""
            )
            sub = (
                f"<div style='font-size:.76rem;color:#666;margin-bottom:4px;'>{e.get('subtitle', '')}</div>"
                if e.get('subtitle') else ""
            )
            bullets = "".join(
                f"<div style='font-size:.8rem;color:#444;padding-left:8px;border-left:2px solid #e5b8dc;margin:3px 0;'>• {b}</div>"
                for b in e.get('bullets', [])[:3]
            )
            exp_html += (
                f"<div class='ra-exp-card'>"
                f"<div class='ra-exp-title'>{e.get('title', '')}{dur}</div>"
                f"{sub}{bullets}</div>"
            )
    else:
        exp_html = "<span class='empty-hint'>No work experience found in resume.</span>"

    # Projects
    if proj_list:
        proj_html = ""
        for p in proj_list:
            gh = (
                f"<div style='font-size:.73rem;color:#777;margin-bottom:4px;'>🐙 {p['github']}</div>"
                if p.get('github') else ""
            )
            descs = "".join(
                f"<div class='ra-proj-desc'>• {d}</div>"
                for d in p.get('description', [])[:2]
            )
            proj_html += (
                f"<div class='ra-proj-card'>"
                f"<div class='ra-proj-name'>{p.get('name', '')}</div>"
                f"{gh}{descs}</div>"
            )
    else:
        proj_html = "<span class='empty-hint'>No projects found in resume.</span>"

    # Certifications
    if cert_list:
        cert_badges = "".join(
            f"<span class='badge badge-cert'>{c[:70]}</span>" for c in cert_list
        )
        cert_html = f"<div class='badge-container'>{cert_badges}</div>"
    else:
        cert_html = "<span class='empty-hint'>No certifications found in resume.</span>"

    # Render two-column layout for resume sections
    r1, r2 = st.columns(2, gap="medium")
    with r1:
        st.markdown(
            f"<div class='ma-card'><div class='ma-section-title'>🎓 Education</div>{edu_html}</div>",
            unsafe_allow_html=True
        )
        st.markdown(
            f"<div class='ma-card'><div class='ma-section-title'>💼 Work Experience</div>{exp_html}</div>",
            unsafe_allow_html=True
        )
    with r2:
        st.markdown(
            f"<div class='ma-card'><div class='ma-section-title'>🚀 Projects</div>{proj_html}</div>",
            unsafe_allow_html=True
        )
        st.markdown(
            f"<div class='ma-card'><div class='ma-section-title'>🥇 Certifications & Courses</div>{cert_html}</div>",
            unsafe_allow_html=True
        )

    if st.button("🔄 Re-analyse Resume", key="reanalyse"):
        st.switch_page("pages/2_Resume_Analysis.py")

st.markdown('</div>', unsafe_allow_html=True)
