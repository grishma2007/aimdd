import streamlit as st
import sys
import os
import time

# Ensure root directory is on sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import utils.api_client as api

# Custom Styling
st.markdown("""
<style>
    /* 1. COMPLETELY HIDE SIDEBAR & TOGGLE ARROWS ON AUTH PAGE */
    [data-testid="stSidebar"], 
    section[data-testid="stSidebar"], 
    [data-testid="collapsedControl"],
    [data-testid="stSidebarCollapsedControl"],
    [data-testid="stSidebarCollapseButton"],
    div[data-testid="stSidebarNav"],
    button[data-testid="baseButton-header"],
    button[kind="header"] {
        display: none !important;
        visibility: hidden !important;
        width: 0 !important;
        height: 0 !important;
    }
    
    /* 2. HEADER TRANSPARENCY & TOP PADDING (ELIMINATES OVERLAP) */
    header[data-testid="stHeader"] {
        background: transparent !important;
    }
    .block-container {
        padding-top: 5.5rem !important;
        padding-bottom: 4rem !important;
        max-width: 920px !important;
        margin: 0 auto !important;
    }
    
    /* 3. HERO HEADER */
    .hero-header {
        text-align: center;
        margin-top: 1rem;
        margin-bottom: 2.8rem;
    }
    .hero-icon-circle {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 58px;
        height: 58px;
        background: #eff6ff;
        border-radius: 50%;
        color: #2563eb;
        font-size: 1.8rem;
        margin-bottom: 0.85rem;
        border: 1px solid #dbeafe;
    }
    .hero-title {
        font-size: 2.35rem;
        font-weight: 800;
        color: #0f172a;
        margin: 0 0 0.5rem 0;
        letter-spacing: -0.03em;
    }
    .hero-subtitle {
        font-size: 1.05rem;
        color: #64748b;
        margin: 0;
        font-weight: 400;
    }

    /* 4. SELECTION ROLE CARDS (FORCED EQUAL SIZE & ALIGNMENT) */
    .role-card {
        background: #ffffff;
        border: 1.5px solid #e2e8f0;
        border-radius: 18px;
        padding: 2.2rem 1.8rem;
        text-align: center;
        box-shadow: 0 4px 20px -3px rgba(15, 23, 42, 0.05);
        transition: all 0.25s ease;
        height: 340px !important;
        box-sizing: border-box !important;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
    }
    .role-card:hover {
        border-color: #3b82f6;
        box-shadow: 0 12px 28px -5px rgba(59, 130, 246, 0.12);
        transform: translateY(-2px);
    }
    
    .role-icon-box {
        width: 64px;
        height: 64px;
        border-radius: 16px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 2rem;
        margin-bottom: 1.1rem;
    }
    .student-icon-box {
        background: #eff6ff;
        color: #2563eb;
        border: 1px solid #dbeafe;
    }
    .recruiter-icon-box {
        background: #ecfdf5;
        color: #059669;
        border: 1px solid #d1fae5;
    }

    .role-title {
        font-size: 1.45rem;
        font-weight: 700;
        color: #0f172a;
        margin: 0 0 0.25rem 0;
    }
    .role-badge {
        display: inline-block;
        font-size: 0.82rem;
        font-weight: 600;
        padding: 0.25rem 0.75rem;
        border-radius: 9999px;
        margin-bottom: 0.9rem;
        letter-spacing: 0.02em;
    }
    .badge-stu {
        background: #f1f5f9;
        color: #2563eb;
    }
    .badge-rec {
        background: #f1f5f9;
        color: #059669;
    }

    .role-desc {
        font-size: 0.9rem;
        color: #64748b;
        line-height: 1.55;
        margin: 0;
        max-width: 320px;
    }

    /* 5. DEDICATED AUTH FORM WRAPPER */
    .auth-card-wrapper {
        background: #ffffff;
        border: 1.5px solid #e2e8f0;
        border-radius: 18px;
        padding: 2.2rem 2.4rem;
        box-shadow: 0 10px 25px -5px rgba(15, 23, 42, 0.05);
        margin-top: 1rem;
    }
    .auth-header-pill {
        display: inline-block;
        font-size: 0.82rem;
        font-weight: 700;
        padding: 0.35rem 0.9rem;
        border-radius: 9999px;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 0.75rem;
    }
    .pill-stu {
        background: #eff6ff;
        color: #2563eb;
        border: 1px solid #bfdbfe;
    }
    .pill-rec {
        background: #ecfdf5;
        color: #059669;
        border: 1px solid #a7f3d0;
    }
    
    .smtp-notice {
        background: #f8fafc;
        border-left: 4px solid #3b82f6;
        padding: 0.85rem 1rem;
        border-radius: 6px;
        font-size: 0.85rem;
        color: #475569;
        margin-top: 1.2rem;
        line-height: 1.5;
    }
</style>
""", unsafe_allow_html=True)

# Initialize role selection state in session
if 'auth_selected_role' not in st.session_state:
    st.session_state['auth_selected_role'] = None

# ==============================================================================
# SCREEN 1: WELCOME & ROLE SELECTION (Matches Diagram Flow)
# ==============================================================================
if st.session_state['auth_selected_role'] is None:
    
    # Top Welcome Header
    st.markdown("""
    <div class="hero-header">
        <div class="hero-icon-circle">🌐</div>
        <h1 class="hero-title">Welcome to CareerAI</h1>
        <p class="hero-subtitle">Select your portal to log in or register</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Two Distinct Boxes: Student and Recruiter
    col_stu, col_rec = st.columns(2, gap="large")
    
    with col_stu:
        st.markdown("""
        <div class="role-card">
            <div class="role-icon-box student-icon-box">🎓</div>
            <h2 class="role-title">Student</h2>
            <div class="role-badge badge-stu">Login / Register</div>
            <p class="role-desc">
                Discover your ideal career path with AI, assess academic trajectory, 
                get skill recommendations, and match with verified jobs.
            </p>
        </div>
        <div style="height: 14px;"></div>
        """, unsafe_allow_html=True)
        if st.button("Continue as Student →", key="btn_select_student", type="primary", use_container_width=True):
            st.session_state['auth_selected_role'] = 'Student'
            st.rerun()

    with col_rec:
        st.markdown("""
        <div class="role-card">
            <div class="role-icon-box recruiter-icon-box">💼</div>
            <h2 class="role-title">Recruiter</h2>
            <div class="role-badge badge-rec">Login / Register</div>
            <p class="role-desc">
                Post job opportunities, review applicant pipelines, and evaluate top candidates 
                ranked by semantic AI match scores.
            </p>
        </div>
        <div style="height: 14px;"></div>
        """, unsafe_allow_html=True)
        if st.button("Continue as Recruiter →", key="btn_select_recruiter", type="primary", use_container_width=True):
            st.session_state['auth_selected_role'] = 'Recruiter'
            st.rerun()

# ==============================================================================
# SCREEN 2: DEDICATED AUTHENTICATION (Login / Signup for Selected Role)
# ==============================================================================
else:
    role = st.session_state['auth_selected_role']
    
    # Top Navigation Row with clean Back button
    b_col1, b_col2 = st.columns([1.5, 4])
    with b_col1:
        if st.button("← Back to Role Selection", key="back_to_role_btn"):
            st.session_state['auth_selected_role'] = None
            st.rerun()
            
    st.write("") # Clean vertical spacing
    
    # --------------------------------------------------------------------------
    # STUDENT PORTAL
    # --------------------------------------------------------------------------
    if role == 'Student':
        st.markdown("""
        <div style="text-align: center; margin-bottom: 1.5rem;">
            <div class="auth-header-pill pill-stu">🎓 Student Portal</div>
            <h2 style="font-size: 2rem; font-weight: 800; color: #0f172a; margin: 0 0 0.35rem 0;">Student Authentication</h2>
            <p style="color: #64748b; font-size: 0.95rem; margin: 0;">Log in or create a student profile to access your career tools.</p>
        </div>
        """, unsafe_allow_html=True)
        
        auth_mode = st.radio(
            "Select Action",
            ["Sign In", "Create Account", "Forgot Password"],
            horizontal=True,
            key="stu_portal_mode",
            label_visibility="collapsed"
        )
        
        # --- STUDENT LOGIN ---
        if auth_mode == "Sign In":
            col_left, col_right = st.columns([1.8, 1.2], gap="large")
            
            with col_left:
                st.write("### Sign In")
                
                # Demo autofill state
                if 'stu_autofill' not in st.session_state:
                    st.session_state['stu_autofill'] = False
                
                default_stu_email = "alice@example.com" if st.session_state['stu_autofill'] else ""
                default_stu_pwd = "Student@123" if st.session_state['stu_autofill'] else ""
                
                with st.form("student_login_form"):
                    email = st.text_input("Email Address", value=default_stu_email, placeholder="e.g. alice@example.com")
                    # show_pwd = st.checkbox("Show password", key="stu_login_pwd_toggle")
                    # pwd = st.text_input("Password", value=default_stu_pwd, type="default" if show_pwd else "password", placeholder="Enter your password")
                    pwd = st.text_input("Password",value=default_stu_pwd,type="password",placeholder="Enter your password")
                    submitted = st.form_submit_button("Sign In →", type="primary", use_container_width=True)
                    if submitted:
                        if not email or not pwd:
                            st.error("Please enter both email and password.")
                        else:
                            with st.spinner("Authenticating..."):
                                res = api.login(email.strip(), pwd, "Student")
                                if "error" in res:
                                    st.error(res["error"])
                                else:
                                    user = res.get("user", {})
                                    st.session_state['logged_in'] = True
                                    st.session_state['role'] = 'Student'
                                    st.session_state['user_id'] = user.get('user_id')
                                    st.session_state['student_id'] = user.get('student_id')
                                    st.session_state['name'] = user.get('name') or user.get('full_name')
                                    st.session_state['email'] = user.get('email')
                                    st.session_state['phone'] = user.get('phone', '')
                                    st.session_state['college'] = user.get('college', '')
                                    st.session_state['degree'] = user.get('degree', '')
                                    st.session_state['branch'] = user.get('branch', 'Computer Science')
                                    st.session_state['cgpa'] = float(user.get('cgpa', 8.0))
                                    st.session_state['attendance'] = int(user.get('attendance', 80))
                                    st.session_state['year'] = int(user.get('year', 1))
                                    st.session_state['career_goal'] = user.get('career_goal', '')
                                    st.session_state['student_skills'] = user.get('skills', [])
                                    st.success(f"Welcome back, {st.session_state['name']}! Redirecting to Student Dashboard...")
                                    time.sleep(0.5)
                                    st.rerun()

            with col_right:
                st.markdown("""
                <div style="background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 14px; padding: 1.3rem;">
                    <h4 style="margin: 0 0 0.4rem 0; color: #1e293b;">⚡ Quick Demo Account</h4>
                    <p style="font-size: 0.85rem; color: #64748b; margin-bottom: 0.85rem;">
                        Use pre-seeded credentials to explore the platform without creating a new profile:
                    </p>
                    <div style="background: #ffffff; border: 1px solid #cbd5e1; border-radius: 8px; padding: 0.75rem; font-family: monospace; font-size: 0.85rem; margin-bottom: 1rem;">
                        <strong>Email:</strong> alice@example.com<br>
                        <strong>Pass:</strong> Student@123
                    </div>
                </div>
                """, unsafe_allow_html=True)
                if st.button("Autofill Demo Credentials", key="btn_stu_autofill", use_container_width=True):
                    st.session_state['stu_autofill'] = True
                    st.rerun()

        # --- STUDENT REGISTRATION ---
        elif auth_mode == "Create Account":
            st.write("### Create Student Account")
            st.caption("Fill in your details to register your student profile.")
            
            with st.form("student_reg_form"):
                c1, c2 = st.columns(2)
                with c1:
                    name = st.text_input("Full Name *", placeholder="e.g. John Doe")
                    phone = st.text_input("Phone Number *", placeholder="e.g. +91 9876543210")
                    degree = st.text_input("Course / Degree *", placeholder="e.g. B.Tech Computer Science")
                with c2:
                    email = st.text_input("Email Address *", placeholder="e.g. john@university.edu")
                    college = st.text_input("College / University *", placeholder="e.g. National Institute of Tech")
                
                # show_reg_pwd = st.checkbox("Show passwords", key="stu_reg_pwd_toggle")
                # pwd_type = "default" if show_reg_pwd else "password"
                # p1, p2 = st.columns(2)
                # with p1:
                #     pwd = st.text_input("Password (min 6 characters) *", type=pwd_type, placeholder="Create password")
                # with p2:
                #     confirm_pwd = st.text_input("Confirm Password *", type=pwd_type, placeholder="Re-enter password")
                    
                p1, p2 = st.columns(2)
                with p1:
                    pwd = st.text_input(
                    "Password (min 6 characters) *",
                    type="password",
                    placeholder="Create password"
                    )
                with p2:
                    confirm_pwd = st.text_input(
                    "Confirm Password *",
                    type="password",
                    placeholder="Re-enter password"
                )
                reg_btn = st.form_submit_button("Register & Go to Dashboard →", type="primary", use_container_width=True)
                
                if reg_btn:
                    if not (name and email and phone and college and degree and pwd and confirm_pwd):
                        st.error("Please fill in all required fields marked with *.")
                    elif pwd != confirm_pwd:
                        st.error("Passwords do not match.")
                    elif len(pwd) < 6:
                        st.error("Password must be at least 6 characters long.")
                    else:
                        payload = {
                            "full_name": name.strip(),
                            "email": email.strip(),
                            "phone": phone.strip(),
                            "college": college.strip(),
                            "degree": degree.strip(),
                            "password": pwd,
                            "confirm_password": confirm_pwd,
                            "role": "Student"
                        }
                        with st.spinner("Creating account..."):
                            res = api.register(payload)
                            if "error" in res:
                                st.error(res["error"])
                            else:
                                user = res.get("user", {})
                                st.session_state['logged_in'] = True
                                st.session_state['role'] = 'Student'
                                st.session_state['user_id'] = user.get('user_id')
                                st.session_state['student_id'] = user.get('student_id')
                                st.session_state['name'] = user.get('full_name')
                                st.session_state['email'] = user.get('email')
                                st.session_state['phone'] = user.get('phone')
                                st.session_state['college'] = college
                                st.session_state['degree'] = degree
                                st.session_state['branch'] = degree
                                st.session_state['cgpa'] = 8.0
                                st.session_state['attendance'] = 80
                                st.session_state['year'] = 1
                                st.session_state['career_goal'] = ''
                                st.session_state['student_skills'] = []
                                st.success("Registration successful! Redirecting to Dashboard...")
                                time.sleep(0.5)
                                st.rerun()

        # --- STUDENT FORGOT PASSWORD ---
        else:
            st.write("### Reset Student Password")
            st.caption("Verify your identity with your registered email and phone number to set a new password.")
            
            with st.form("student_reset_form"):
                r_email = st.text_input("Registered Email Address", placeholder="e.g. alice@example.com")
                r_phone = st.text_input("Registered Phone Number", placeholder="e.g. 9876543210")
                
                show_rst_pwd = st.checkbox("Show passwords", key="stu_rst_pwd_toggle")
                rst_type = "default" if show_rst_pwd else "password"
                rp1, rp2 = st.columns(2)
                with rp1:
                    new_pwd = st.text_input("New Password (min 6 chars)", type=rst_type)
                with rp2:
                    conf_pwd = st.text_input("Confirm New Password", type=rst_type)
                    
                reset_btn = st.form_submit_button("Reset Password", type="primary", use_container_width=True)
                if reset_btn:
                    if not (r_email and r_phone and new_pwd and conf_pwd):
                        st.error("All fields are required.")
                    elif new_pwd != conf_pwd:
                        st.error("Passwords do not match.")
                    elif len(new_pwd) < 6:
                        st.error("Password must be at least 6 characters long.")
                    else:
                        with st.spinner("Verifying and resetting password..."):
                            res = api.reset_password({
                                "email": r_email.strip(),
                                "phone": r_phone.strip(),
                                "role": "Student",
                                "new_password": new_pwd,
                                "confirm_password": conf_pwd
                            })
                            if "error" in res:
                                st.error(res["error"])
                            else:
                                st.success("Password reset successfully! Please sign in with your new password.")
            
            st.markdown("""
            <div class="smtp-notice">
                ℹ️ <strong>Production SMTP Integration:</strong><br>
                For email-based password reset links in production, connect your SMTP credentials 
                (<code>SMTP_HOST</code>, <code>SMTP_PORT</code>, <code>SMTP_USER</code>, <code>SMTP_PASSWORD</code>). 
                Immediate phone-verification reset is currently active for local testing.
            </div>
            """, unsafe_allow_html=True)

    # --------------------------------------------------------------------------
    # RECRUITER PORTAL
    # --------------------------------------------------------------------------
    else:
        st.markdown("""
        <div style="text-align: center; margin-bottom: 1.5rem;">
            <div class="auth-header-pill pill-rec">💼 Recruiter Portal</div>
            <h2 style="font-size: 2rem; font-weight: 800; color: #0f172a; margin: 0 0 0.35rem 0;">Recruiter Authentication</h2>
            <p style="color: #64748b; font-size: 0.95rem; margin: 0;">Access the recruiter console to post openings and review AI-ranked talent.</p>
        </div>
        """, unsafe_allow_html=True)
        
        auth_mode = st.radio(
            "Select Action",
            ["Sign In", "Create Account", "Forgot Password"],
            horizontal=True,
            key="rec_portal_mode",
            label_visibility="collapsed"
        )
        
        # --- RECRUITER LOGIN ---
        if auth_mode == "Sign In":
            col_left, col_right = st.columns([1.8, 1.2], gap="large")
            
            with col_left:
                st.write("### Sign In")
                
                if 'rec_autofill' not in st.session_state:
                    st.session_state['rec_autofill'] = False
                
                default_rec_email = "bob@techcorp.com" if st.session_state['rec_autofill'] else ""
                default_rec_pwd = "Recruiter@123" if st.session_state['rec_autofill'] else ""
                
                with st.form("recruiter_login_form"):
                    email = st.text_input("Official Work Email", value=default_rec_email, placeholder="e.g. bob@techcorp.com")
                    # show_pwd = st.checkbox("Show password", key="rec_login_pwd_toggle")
                    # pwd = st.text_input("Password", value=default_rec_pwd, type="default" if show_pwd else "password", placeholder="Enter your password")
                    pwd = st.text_input("Password",value=default_rec_pwd,type="password",placeholder="Enter your password")
                    submitted = st.form_submit_button("Sign In to Console →", type="primary", use_container_width=True)
                    if submitted:
                        if not email or not pwd:
                            st.error("Please enter both email and password.")
                        else:
                            with st.spinner("Authenticating recruiter..."):
                                res = api.login(email.strip(), pwd, "Recruiter")
                                if "error" in res:
                                    st.error(res["error"])
                                else:
                                    user = res.get("user", {})
                                    st.session_state['logged_in'] = True
                                    st.session_state['role'] = 'Recruiter'
                                    st.session_state['user_id'] = user.get('user_id')
                                    st.session_state['recruiter_id'] = user.get('recruiter_id')
                                    st.session_state['recruiter_name'] = user.get('recruiter_name') or user.get('full_name')
                                    st.session_state['company'] = user.get('company', 'Tech Corp')
                                    st.session_state['recruiter_email'] = user.get('email')
                                    st.session_state['phone'] = user.get('phone', '')
                                    st.session_state['designation'] = user.get('designation', '')
                                    st.success(f"Welcome back, {st.session_state['recruiter_name']}! Redirecting to Recruiter Dashboard...")
                                    time.sleep(0.5)
                                    st.rerun()

            with col_right:
                st.markdown("""
                <div style="background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 14px; padding: 1.3rem;">
                    <h4 style="margin: 0 0 0.4rem 0; color: #1e293b;">⚡ Quick Demo Account</h4>
                    <p style="font-size: 0.85rem; color: #64748b; margin-bottom: 0.85rem;">
                        Use pre-seeded credentials to explore the recruiter console immediately:
                    </p>
                    <div style="background: #ffffff; border: 1px solid #cbd5e1; border-radius: 8px; padding: 0.75rem; font-family: monospace; font-size: 0.85rem; margin-bottom: 1rem;">
                        <strong>Email:</strong> bob@techcorp.com<br>
                        <strong>Pass:</strong> Recruiter@123
                    </div>
                </div>
                """, unsafe_allow_html=True)
                if st.button("Autofill Demo Credentials", key="btn_rec_autofill", use_container_width=True):
                    st.session_state['rec_autofill'] = True
                    st.rerun()

        # --- RECRUITER REGISTRATION ---
        elif auth_mode == "Create Account":
            st.write("### Create Recruiter Account")
            st.caption("Register your company account to post jobs and rank candidates.")
            
            with st.form("recruiter_reg_form"):
                rc1, rc2 = st.columns(2)
                with rc1:
                    name = st.text_input("Full Name *", placeholder="e.g. Sarah Jenkins")
                    company = st.text_input("Company Name *", placeholder="e.g. CloudScale AI")
                    desig = st.text_input("Designation *", placeholder="e.g. Head of Talent Acquisition")
                with rc2:
                    email = st.text_input("Official Work Email *", placeholder="e.g. s.jenkins@cloudscale.io")
                    phone = st.text_input("Phone Number *", placeholder="e.g. +91 9123456789")
                    
                p1, p2 = st.columns(2)
                with p1:
                    pwd = st.text_input(
                        "Password (min 6 characters) *",
                        type="password",
                        placeholder="Create password"
                    )
                
                with p2:
                    confirm_pwd = st.text_input(
                        "Confirm Password *",
                        type="password",
                        placeholder="Re-enter password"
                    )
                reg_btn = st.form_submit_button("Register & Go to Console →", type="primary", use_container_width=True)
                
                if reg_btn:
                    if not (name and company and email and phone and desig and pwd and confirm_pwd):
                        st.error("Please fill in all required fields marked with *.")
                    elif pwd != confirm_pwd:
                        st.error("Passwords do not match.")
                    elif len(pwd) < 6:
                        st.error("Password must be at least 6 characters long.")
                    else:
                        payload = {
                            "full_name": name.strip(),
                            "company": company.strip(),
                            "email": email.strip(),
                            "phone": phone.strip(),
                            "designation": desig.strip(),
                            "password": pwd,
                            "confirm_password": confirm_pwd,
                            "role": "Recruiter"
                        }
                        with st.spinner("Registering recruiter..."):
                            res = api.register(payload)
                            if "error" in res:
                                st.error(res["error"])
                            else:
                                user = res.get("user", {})
                                st.session_state['logged_in'] = True
                                st.session_state['role'] = 'Recruiter'
                                st.session_state['user_id'] = user.get('user_id')
                                st.session_state['recruiter_id'] = user.get('recruiter_id')
                                st.session_state['recruiter_name'] = user.get('full_name')
                                st.session_state['company'] = company
                                st.session_state['recruiter_email'] = user.get('email')
                                st.session_state['phone'] = phone
                                st.session_state['designation'] = desig
                                st.success("Recruiter account registered! Redirecting to Dashboard...")
                                time.sleep(0.5)
                                st.rerun()

        # --- RECRUITER FORGOT PASSWORD ---
        else:
            st.write("### Reset Recruiter Password")
            st.caption("Verify your registered work email and phone number to set a new password.")
            
            with st.form("recruiter_reset_form"):
                r_email = st.text_input("Registered Work Email", placeholder="e.g. bob@techcorp.com")
                r_phone = st.text_input("Registered Phone Number", placeholder="e.g. 9123456780")
                
                show_rst_pwd = st.checkbox("Show passwords", key="rec_rst_pwd_toggle")
                rst_type = "default" if show_rst_pwd else "password"
                rp1, rp2 = st.columns(2)
                with rp1:
                    new_pwd = st.text_input("New Password (min 6 chars)", type=rst_type)
                with rp2:
                    conf_pwd = st.text_input("Confirm New Password", type=rst_type)
                    
                reset_btn = st.form_submit_button("Reset Password", type="primary", use_container_width=True)
                if reset_btn:
                    if not (r_email and r_phone and new_pwd and conf_pwd):
                        st.error("All fields are required.")
                    elif new_pwd != conf_pwd:
                        st.error("Passwords do not match.")
                    elif len(new_pwd) < 6:
                        st.error("Password must be at least 6 characters long.")
                    else:
                        with st.spinner("Verifying and resetting password..."):
                            res = api.reset_password({
                                "email": r_email.strip(),
                                "phone": r_phone.strip(),
                                "role": "Recruiter",
                                "new_password": new_pwd,
                                "confirm_password": conf_pwd
                            })
                            if "error" in res:
                                st.error(res["error"])
                            else:
                                st.success("Password reset successfully! Please sign in with your new password.")
            
            st.markdown("""
            <div class="smtp-notice">
                ℹ️ <strong>Production SMTP Integration:</strong><br>
                For automated password reset links sent via email in a production deployment, 
                configure an SMTP service provider (e.g. SendGrid, Amazon SES, or custom SMTP server) 
                with environment variables: <code>SMTP_HOST</code>, <code>SMTP_PORT</code>, <code>SMTP_USER</code>, 
                and <code>SMTP_PASSWORD</code>. Identity phone-verification is currently enabled for immediate, secure local operation.
            </div>
            """, unsafe_allow_html=True)
