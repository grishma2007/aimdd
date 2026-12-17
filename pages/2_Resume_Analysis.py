import streamlit as st
import sys
import os
import requests

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

st.set_page_config(page_title="Resume Analysis · CareerAI", page_icon="📄", layout="wide")

# ── Resume Analysis page styling ──────────────────────────────────────────────
# CHANGED: Updated the page to a light theme so text no longer blends into
# white backgrounds. Existing layout, solid colors, and section structure remain.

st.markdown("""
<style>
.ra-header {
    text-align: center;
    padding: 1.2rem 0 .8rem;
}

.ra-header h1 {
    font-size: 2.2rem;
    font-weight: 800;
    color: #334155 !important;
    margin: 0;
}

/* CHANGED: Dark, readable subtitle on the light page */
.ra-header p {
    color: #555555 !important;
    font-size: .95rem;
    margin: .3rem 0 0;
}

/* CHANGED: Solid white cards with a subtle border instead of transparent cards */
.card {
    background: #ffffff !important;
    border: 1px solid #e5e7eb;
    border-radius: 16px;
    padding: 1.3rem 1.5rem;
    margin-bottom: 1rem;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
}

/* CHANGED: Dark section headings */
.sh {
    font-size: 1.05rem;
    font-weight: 700;
    color: #222222 !important;
    margin: 0 0 .85rem;
    padding-bottom: .55rem;
    border-bottom: 1px solid #eeeeee;
}

.stats-row {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: .7rem;
    margin-bottom: 1rem;
}

/* CHANGED: Light stat cards */
.stat {
    background: #ffffff;
    border: 1px solid #e5e7eb;
    border-radius: 12px;
    padding: .85rem;
    text-align: center;
}

.stat-val {
    font-size: 1.6rem;
    font-weight: 800;
}

/* CHANGED: Dark stat labels */
.stat-lbl {
    font-size: .7rem;
    color: #666666 !important;
    margin-top: 2px;
}

.chips {
    display: flex;
    flex-wrap: wrap;
    gap: 5px;
}

.chip {
    display: inline-flex;
    align-items: center;
    padding: 4px 12px;
    border-radius: 20px;
    font-size: .78rem;
    font-weight: 600;
}

/* Simple solid-color skill chips */
.chip-tech {
    background: #e8edff;
    color: #334a9b;
}

.chip-soft {
    background: #fce7f3;
    color: #9d286b;
}

.chip-cert {
    background: #e0f2fe;
    color: #075985;
}

.ci-row {
    display: flex;
    flex-wrap: wrap;
    gap: .6rem;
}

/* CHANGED: Contact details now use dark text on a light chip */
.ci {
    background: #f1f3f9;
    border-radius: 8px;
    padding: 5px 11px;
    color: #333333 !important;
    font-size: .83rem;
}

.score-wrap {
    display: flex;
    align-items: center;
    gap: 1.4rem;
    padding: .3rem 0;
}

.score-num {
    font-size: 2.8rem;
    font-weight: 800;
    line-height: 1;
}

.bar-bg {
    flex: 1;
    height: 9px;
    background: #eeeeee;
    border-radius: 9px;
    overflow: hidden;
}

.bar-fill {
    height: 100%;
    border-radius: 9px;
    background: #667eea;
}

/* CHANGED: Score caption is readable on white */
.score-lbl {
    font-size: .8rem;
    color: #777777 !important;
    margin-top: 4px;
}

/* CHANGED: Education card text uses dark colors */
.edu-entry {
    background: #f3f5ff;
    border-left: 4px solid #667eea;
    border-radius: 8px;
    padding: 9px 13px;
    margin-bottom: 7px;
    color: #333333 !important;
    font-size: .87rem;
    line-height: 1.6;
}

.edu-meta {
    font-size: .76rem;
    color: #666666 !important;
    margin-top: 3px;
}

/* CHANGED: Experience card text is readable */
.exp-card {
    background: #fff5fc;
    border-left: 4px solid #d66bc5;
    border-radius: 8px;
    padding: 11px 13px;
    margin-bottom: 9px;
}

.exp-title {
    font-weight: 700;
    font-size: .9rem;
    color: #a33b91 !important;
    margin-bottom: 2px;
}

.exp-sub {
    font-size: .76rem;
    color: #666666 !important;
    margin-bottom: 5px;
}

.exp-b {
    font-size: .82rem;
    color: #444444 !important;
    padding: 2px 0 2px 9px;
    border-left: 2px solid #e5b8dc;
    margin: 3px 0;
}

.proj-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: .8rem;
}

/* CHANGED: Project cards use a pale blue background */
.proj-card {
    background: #f1f8ff;
    border-left: 4px solid #4facfe;
    border-radius: 8px;
    padding: 11px 13px;
}

.proj-name {
    font-weight: 700;
    color: #2476b9 !important;
    font-size: .9rem;
    margin-bottom: 3px;
}

.proj-gh {
    font-size: .73rem;
    color: #777777 !important;
    margin-bottom: 4px;
}

.proj-desc {
    font-size: .81rem;
    color: #444444 !important;
}

/* CHANGED: Empty-state messages use readable grey */
.empty {
    color: #777777 !important;
    font-size: .86rem;
    font-style: italic;
}

/* CHANGED: Upload panel has a white background */
.upload-box {
    background: #ffffff !important;
    border: 2px dashed #a5aef0;
    border-radius: 14px;
    padding: 1.3rem 1.5rem;
    margin-bottom: .8rem;
}

/* CHANGED: Tips text is dark */
.tips-li {
    color: #444444 !important;
    font-size: .83rem;
    line-height: 1.9;
}

/* CHANGED: File uploader uses a pale background */
div[data-testid="stFileUploader"] > div {
    background: #f7f8ff !important;
    border: 2px dashed #a5aef0 !important;
    border-radius: 12px !important;
}

/* CHANGED: Fix inline white/low-opacity text in the light theme */
.upload-box [style*="color:rgba(255,255,255"],
.card [style*="color:rgba(255,255,255"],
.ra-header [style*="color:rgba(255,255,255"] {
    color: #444444 !important;
}

/* CHANGED: Improve the initial empty-state text */
.ra-empty-title {
    color: #555555 !important;
    font-weight: 500;
    margin: 0;
}

.ra-empty-caption {
    color: #777777 !important;
    font-size: .86rem;
    margin-top: .5rem;
}

/* CHANGED: Responsive layout for smaller screens */
@media (max-width: 700px) {
    .stats-row {
        grid-template-columns: repeat(2, 1fr);
    }

    .proj-grid {
        grid-template-columns: 1fr;
    }
}
</style>
""", unsafe_allow_html=True)

API_BASE = "http://localhost:5000"


def H(s):
    st.markdown(s, unsafe_allow_html=True)


# ── Auth guard ────────────────────────────────────────────────────────────────
if not st.session_state.get('logged_in') or st.session_state.get('role') != 'Student':
    H(
        "<div style='text-align:center;padding:3rem;'>"
        "<div style='font-size:3rem;'>🔒</div>"
        "<h2 style='color:#222222;'>Access Denied</h2>"
        "<p style='color:#555555;'>Sign in as a Student.</p>"
        "</div>"
    )
    st.stop()


H(
    "<div class='ra-header'>"
    "<h1>📄 Resume Analysis</h1>"
    "<p>Upload your resume for a full AI-powered breakdown of your profile</p>"
    "</div>"
)

left, right = st.columns([1, 2], gap="large")

with left:
    H("<div class='upload-box'><div class='sh'>⬆️ Upload Resume</div>")

    uploaded = st.file_uploader(
        "",
        type=["pdf", "jpg", "jpeg", "png"],
        label_visibility="collapsed"
    )

    if uploaded:
        if "image" in uploaded.type:
            st.image(uploaded, use_container_width=True)
        else:
            H(
                f"<div style='text-align:center;padding:.5rem;'>"
                f"<div style='font-size:2.2rem;'>📑</div>"
                f"<div style='color:#555555;font-size:.83rem;margin-top:3px;'>"
                f"{uploaded.name}<br>{uploaded.size // 1024} KB"
                f"</div></div>"
            )

    H("</div>")

    analyse_clicked = st.button(
        "🔍 Analyse Resume",
        disabled=(uploaded is None),
        key="analyse_btn"
    )

    H(
        "<div class='card'>"
        "<div class='sh'>💡 Tips for Best Results</div>"
        "<ul style='padding-left:1rem;margin:0;'>"
        "<li class='tips-li'>Use a <strong>text-based PDF</strong> for highest accuracy</li>"
        "<li class='tips-li'>Include clear section headings: "
        "<strong>Education, Experience, Projects, Skills</strong></li>"
        "<li class='tips-li'>High-resolution image if uploading a photo scan</li>"
        "</ul></div>"
    )

with right:
    # ── Step 1: Run analysis only when Analyse button is clicked ──────────────
    if uploaded and analyse_clicked:
        file_bytes = uploaded.getvalue()

        with st.spinner("🧠 Analysing your resume…"):
            result, warn = None, None

            try:
                resp = requests.post(
                    f"{API_BASE}/analyze_resume",
                    files={"file": (uploaded.name, file_bytes, uploaded.type)},
                    timeout=30
                )

                if resp.status_code == 200:
                    body = resp.json()
                    result = body.get("result")
                    warn = body.get("warning")
                else:
                    warn = f"API error {resp.status_code}"

            except Exception:
                pass

            if result is None:
                try:
                    sys.path.insert(
                        0,
                        os.path.abspath(
                            os.path.join(os.path.dirname(__file__), '..')
                        )
                    )
                    from backend.resume_parser import (
                        extract_text_from_pdf,
                        extract_text_from_image,
                        parse_resume_sections
                    )

                    extracted_text = (
                        extract_text_from_pdf(file_bytes)
                        if "pdf" in uploaded.type
                        else (extract_text_from_image(file_bytes) or "")
                    )

                    result = (
                        parse_resume_sections(extracted_text)
                        if extracted_text else None
                    )

                    if not extracted_text:
                        warn = (
                            "Could not extract text from image "
                            "(OCR unavailable). Please upload a PDF."
                        )

                except Exception as e:
                    warn = f"Parser error: {e}"

        if warn:
            st.warning(warn)

        if result:
            # ── KEY FIX: store result in session state immediately so it
            #    survives the rerun triggered by clicking "Save to My Profile"
            st.session_state['_analysis_result']   = result
            st.session_state['_analysis_filename']  = uploaded.name if uploaded else ''
            st.session_state['_analysis_warn']      = warn
        elif not warn:
            st.error(
                "No text could be extracted. "
                "Try uploading a text-based PDF."
            )

    # ── Step 2: Display results from session state ────────────────────────────
    # This block runs on EVERY rerun (including when Save button is clicked),
    # so the analysis card stays visible and the save logic can read all vars.
    _cached = st.session_state.get('_analysis_result')

    if _cached:
        tech    = _cached.get('tech_skills', [])
        soft    = _cached.get('soft_skills', [])
        edu     = _cached.get('education', [])
        exp     = _cached.get('experience', [])
        proj    = _cached.get('projects', [])
        certs   = _cached.get('certifications', [])
        score   = _cached.get('skill_score', 0)
        words   = _cached.get('word_count', 0)
        contact = _cached.get('contact', {})
        _fname  = st.session_state.get('_analysis_filename', 'unknown')

        # ── Stats ───────────────────────────────────────────────────────
        H(
            f"<div class='stats-row'>"
            f"<div class='stat'><div class='stat-val' "
            f"style='color:#5267b8;'>"
            f"{len(tech)}</div><div class='stat-lbl'>Tech Skills</div></div>"
            f"<div class='stat'><div class='stat-val' "
            f"style='color:#c04d91;'>"
            f"{len(soft)}</div><div class='stat-lbl'>Soft Skills</div></div>"
            f"<div class='stat'><div class='stat-val' "
            f"style='color:#1683bd;'>"
            f"{len(proj)}</div><div class='stat-lbl'>Projects</div></div>"
            f"<div class='stat'><div class='stat-val' "
            f"style='color:#21865b;'>"
            f"{words}</div><div class='stat-lbl'>Words</div></div>"
            f"</div>"
        )

        # ── Contact ─────────────────────────────────────────────────────
        if any(contact.values()):
            items = ""

            if contact.get('name'):
                items += f"<div class='ci'>🧑 {contact['name']}</div>"
            if contact.get('email'):
                items += f"<div class='ci'>✉️ {contact['email']}</div>"
            if contact.get('phone'):
                items += f"<div class='ci'>📞 {contact['phone']}</div>"
            if contact.get('github'):
                items += f"<div class='ci'>🐙 {contact['github']}</div>"
            if contact.get('linkedin'):
                items += f"<div class='ci'>💼 {contact['linkedin']}</div>"

            H(
                f"<div class='card'>"
                f"<div class='sh'>👤 Contact Information</div>"
                f"<div class='ci-row'>{items}</div></div>"
            )

        # ── Skill Score ─────────────────────────────────────────────────
        col = (
            "#43e97b" if score >= 70
            else "#f093fb" if score >= 40
            else "#f5576c"
        )
        lvl = (
            "🌟 Excellent" if score >= 70
            else "✅ Good" if score >= 40
            else "⚠️ Needs Improvement"
        )

        H(
            f"<div class='card'><div class='sh'>📊 Skill Match Score</div>"
            f"<div class='score-wrap'>"
            f"<div><div class='score-num' "
            f"style='color:{col};'>"
            f"{score}%</div>"
            f"<div class='score-lbl'>vs Job Market</div></div>"
            f"<div style='flex:1;'>"
            f"<div class='bar-bg'><div class='bar-fill' "
            f"style='width:{score}%;'></div></div>"
            f"<div style='color:#555555;font-size:.83rem;margin-top:5px;'>"
            f"{lvl}</div></div></div></div>"
        )

        # ── Technical Skills ───────────────────────────────────────────
        chips = (
            "".join(
                f"<span class='chip chip-tech'>{skill}</span>"
                for skill in sorted(tech)
            )
            if tech else
            "<span class='empty'>No technical skills detected.</span>"
        )
        H(
            f"<div class='card'><div class='sh'>⚙️ Technical Skills</div>"
            f"<div class='chips'>{chips}</div></div>"
        )

        # ── Soft Skills ─────────────────────────────────────────────────
        chips = (
            "".join(
                f"<span class='chip chip-soft'>{skill}</span>"
                for skill in sorted(soft)
            )
            if soft else
            "<span class='empty'>No soft skills detected.</span>"
        )
        H(
            f"<div class='card'><div class='sh'>🤝 Soft Skills</div>"
            f"<div class='chips'>{chips}</div></div>"
        )

        # ── Education ───────────────────────────────────────────────────
        if edu:
            edu_html = ""

            for e in edu:
                meta = []

                if e.get('gpa'):
                    meta.append(f"GPA: {e['gpa']}")
                if e.get('years'):
                    meta.append(e['years'])

                meta_str = " | ".join(meta)
                meta_div = (
                    f"<div class='edu-meta'>{meta_str}</div>"
                    if meta_str else ""
                )

                edu_html += (
                    f"<div class='edu-entry'>"
                    f"&#128218; {e.get('degree', '')}{meta_div}</div>"
                )
        else:
            edu_html = (
                "<span class='empty'>"
                "No education details detected.</span>"
            )

        H(
            f"<div class='card'><div class='sh'>&#127979; Education</div>"
            f"{edu_html}</div>"
        )

        # ── Experience ──────────────────────────────────────────────────
        if exp:
            exp_html = ""

            for e in exp:
                dur = (
                    f" <span style='color:#777777;font-size:.74rem;'>"
                    f"{e.get('duration', '')}</span>"
                    if e.get('duration') else ""
                )

                sub = (
                    f"<div class='exp-sub'>{e.get('subtitle', '')}</div>"
                    if e.get('subtitle') else ""
                )

                bullets = "".join(
                    f"<div class='exp-b'>&#8226; {bullet}</div>"
                    for bullet in e.get('bullets', [])[:5]
                )

                exp_html += (
                    f"<div class='exp-card'>"
                    f"<div class='exp-title'>"
                    f"{e.get('title', '')}{dur}</div>"
                    f"{sub}{bullets}</div>"
                )
        else:
            exp_html = (
                "<span class='empty'>"
                "No work experience detected. Add an "
                "\"Experience\" or \"Internship\" section heading "
                "to your resume.</span>"
            )

        H(
            f"<div class='card'><div class='sh'>&#128188; Experience</div>"
            f"{exp_html}</div>"
        )

        # ── Projects ────────────────────────────────────────────────────
        if proj:
            cards = ""

            for project in proj:
                gh = (
                    f"<div class='proj-gh'>&#128025; "
                    f"{project['github']}</div>"
                    if project.get('github') else ""
                )

                descs = "".join(
                    f"<div class='proj-desc'>&#8226; {description}</div>"
                    for description in project.get('description', [])[:3]
                )

                cards += (
                    f"<div class='proj-card'>"
                    f"<div class='proj-name'>"
                    f"{project.get('name', '')}</div>"
                    f"{gh}{descs}</div>"
                )

            proj_html = f"<div class='proj-grid'>{cards}</div>"
        else:
            proj_html = (
                "<span class='empty'>"
                "No projects detected. Add a \"Projects\" section "
                "with project names and descriptions.</span>"
            )

        H(
            f"<div class='card'><div class='sh'>&#128640; Projects</div>"
            f"{proj_html}</div>"
        )

        # ── Certifications ──────────────────────────────────────────────
        if certs:
            chips = "".join(
                f"<span class='chip chip-cert'>{cert[:70]}</span>"
                for cert in certs
            )

            H(
                f"<div class='card'>"
                f"<div class='sh'>&#127885; Certifications &amp; Courses</div>"
                f"<div class='chips'>{chips}</div></div>"
            )

        # ── Save to Profile ─────────────────────────────────────────────
        # Always visible once analysis is done — survives save-button reruns
        if tech:
            H(
                "<div class='card'>"
                "<div class='sh'>&#11014;&#65039; Save to Profile</div>"
                "<p style='color:#555555;font-size:.86rem;margin:0 0 .7rem;'>"
                "Push detected skills and full analysis to your profile "
                "for career matching and recommendations.</p>"
            )

            if st.button("💾 Save to My Profile", key="save_skills"):
                sid = st.session_state.get('student_id')
                if not sid:
                    st.error("⚠️ No Student ID found. Please save your Student Profile first.")
                else:
                    saved_ok = False
                    # 1. Save skills to student profile
                    try:
                        r = requests.put(
                            f"{API_BASE}/students/{sid}",
                            json={"skills": ", ".join(tech)},
                            timeout=10
                        )
                        if r.status_code == 200:
                            saved_ok = True
                    except Exception:
                        pass

                    # 2. Save full resume analysis (for My Account + Recommendations)
                    try:
                        payload = {
                            "resume_name": _fname,
                            "skill_score": score,
                            "word_count":  words,
                            "contact_name":    contact.get('name', ''),
                            "contact_email":   contact.get('email', ''),
                            "contact_phone":   contact.get('phone', ''),
                            "contact_github":  contact.get('github', ''),
                            "contact_linkedin": contact.get('linkedin', ''),
                            "result": _cached
                        }
                        ra = requests.post(
                            f"{API_BASE}/students/{sid}/resume_analysis",
                            json=payload,
                            timeout=10
                        )
                        if ra.status_code in (200, 201):
                            saved_ok = True
                    except Exception:
                        pass

                    # Always write to session state — this is what My Account
                    # and Recommendations read on the very next page load
                    st.session_state['student_skills']            = tech
                    st.session_state['_resume_analysis_local']    = _cached
                    st.session_state['_resume_analysis_meta']     = {
                        'resume_name': _fname,
                        'skill_score': score,
                        'word_count':  words,
                    }

                    if saved_ok:
                        st.success(
                            "✅ Saved! Your skills now appear in "
                            "**My Account** and **Recommendations**."
                        )
                    else:
                        st.warning(
                            "⚠️ Server unreachable — skills saved for this session. "
                            "They will appear in My Account and Recommendations now."
                        )

            H("</div>")

    elif not uploaded:
        H(
            "<div style='display:flex;flex-direction:column;"
            "align-items:center;justify-content:center;height:360px;"
            "text-align:center;'>"
            "<div style='font-size:4.5rem;opacity:.25;margin-bottom:1rem;'>"
            "&#128196;</div>"
            "<h3 class='ra-empty-title'>"
            "Upload your resume to get started</h3>"
            "<p class='ra-empty-caption'>"
            "PDF &nbsp;&#183;&nbsp; JPG &nbsp;&#183;&nbsp; JPEG "
            "&nbsp;&#183;&nbsp; PNG</p></div>"
        )
