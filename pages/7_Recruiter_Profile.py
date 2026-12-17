import streamlit as st
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

st.title("Recruiter Profile")

if not st.session_state.get('logged_in') or st.session_state.get('role') != 'Recruiter':
    st.warning("⚠️ Access Denied: Please sign in as a Recruiter to access this page.")
    st.stop()

with st.form("recruiter_profile_form"):
    st.write("Enter your company and recruiter details.")
    name = st.text_input("Recruiter Name", value=st.session_state.get('recruiter_name', 'Bob Recruiter'))
    company = st.text_input("Company Name", value=st.session_state.get('company', 'Tech Corp'))
    email = st.text_input("Work Email", value=st.session_state.get('recruiter_email', 'bob@techcorp.com'))
    phone = st.text_input("Phone Number", value=st.session_state.get('phone', ''))
    designation = st.text_input("Designation", value=st.session_state.get('designation', 'Recruiter'))
    
    submitted = st.form_submit_button("Save Profile")
    if submitted:
        if name and company and email:
            # Save to session state
            st.session_state['recruiter_name'] = name
            st.session_state['company'] = company
            st.session_state['recruiter_email'] = email
            st.session_state['phone'] = phone
            st.session_state['designation'] = designation
            
            rec_id = st.session_state.get('recruiter_id', 1)
            st.success(f"Recruiter profile saved successfully! (Recruiter ID: {rec_id})")
        else:
            st.error("Name, Company, and Work Email are required.")

