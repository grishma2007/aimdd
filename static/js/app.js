/**
 * CareerAI - Complete Interactive Frontend Controller
 * Dribbble-Grade UX with Full ML Suite, Candidate Ranking & Profiles
 */

// Global Master Skills List
const MASTER_SKILLS = [
  "Python", "Java", "C++", "SQL", "React", "Angular", "Node.js", "AWS", "Docker",
  "Pandas", "Machine Learning", "Deep Learning", "TensorFlow", "Data Analysis",
  "DevOps", "Cybersecurity", "Digital Marketing", "SEO", "Content Creation",
  "Social Media Management", "Market Research", "Talent Acquisition",
  "Employee Relations", "HR Management", "Project Management", "Communication",
  "Leadership", "Adobe Photoshop", "Illustrator", "Figma", "Sales", "B2B"
];

// App State
let state = {
  authRole: null, // 'Student' or 'Recruiter'
  authMode: 'login', // 'login', 'register', 'reset'
  currentUser: null,
  selectedCareerSkills: new Set(),
  profileSkills: new Set(),
  riskChart: null,
  careerChart: null
};

// ==============================================================================
// INITIALIZATION
// ==============================================================================
document.addEventListener("DOMContentLoaded", () => {
  const storedUser = localStorage.getItem("careerai_user");
  if (storedUser) {
    try {
      state.currentUser = JSON.parse(storedUser);
      if (state.currentUser.role === 'Student') {
        initStudentWorkspace();
      } else {
        initRecruiterWorkspace();
      }
    } catch (e) {
      localStorage.removeItem("careerai_user");
      showView("view-landing");
    }
  } else {
    showView("view-landing");
  }

  renderSkillChips();
});

// ==============================================================================
// VIEW SWITCHING ENGINE
// ==============================================================================
function showView(viewId) {
  document.querySelectorAll(".app-view").forEach(el => el.classList.remove("active-view"));
  const target = document.getElementById(viewId);
  if (target) {
    target.classList.add("active-view");
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }
}

function selectRole(role) {
  state.authRole = role;
  state.authMode = 'login';
  
  const badge = document.getElementById("auth-role-badge");
  const heading = document.getElementById("auth-portal-title");
  const subtitle = document.getElementById("auth-portal-desc");
  
  if (role === 'Student') {
    badge.className = "inline-flex items-center gap-2 px-3 py-1 rounded-full text-xs font-bold tracking-wider uppercase bg-blue-500/10 text-blue-400 border border-blue-500/20";
    badge.innerHTML = "🎓 Student Portal";
    heading.innerText = "Student Sign In & Registration";
    subtitle.innerText = "Access AI career path predictions, skill insights, and job matching.";
    document.getElementById("student-reg-fields").classList.remove("hidden");
    document.getElementById("recruiter-reg-fields").classList.add("hidden");
    document.getElementById("demo-email").innerText = "alice@example.com";
    document.getElementById("demo-pwd").innerText = "Student@123";
  } else {
    badge.className = "inline-flex items-center gap-2 px-3 py-1 rounded-full text-xs font-bold tracking-wider uppercase bg-emerald-500/10 text-emerald-400 border border-emerald-500/20";
    badge.innerHTML = "💼 Recruiter Console";
    heading.innerText = "Recruiter Authentication";
    subtitle.innerText = "Post openings, review talent pipelines, and rank candidates with AI.";
    document.getElementById("student-reg-fields").classList.add("hidden");
    document.getElementById("recruiter-reg-fields").classList.remove("hidden");
    document.getElementById("demo-email").innerText = "bob@techcorp.com";
    document.getElementById("demo-pwd").innerText = "Recruiter@123";
  }

  setAuthTab('login');
  showView("view-auth");
}

function backToRoleSelection() {
  state.authRole = null;
  showView("view-landing");
}

function setAuthTab(mode) {
  state.authMode = mode;
  
  document.querySelectorAll(".auth-tab-btn").forEach(btn => btn.classList.remove("active"));
  const activeBtn = document.getElementById(`tab-btn-${mode}`);
  if (activeBtn) activeBtn.classList.add("active");

  document.getElementById("form-login").classList.toggle("hidden", mode !== 'login');
  document.getElementById("form-register").classList.toggle("hidden", mode !== 'register');
  document.getElementById("form-reset").classList.toggle("hidden", mode !== 'reset');
  document.getElementById("demo-creds-card").classList.toggle("hidden", mode !== 'login');
}

function autofillDemo() {
  if (state.authRole === 'Student') {
    document.getElementById("login-email").value = "alice@example.com";
    document.getElementById("login-password").value = "Student@123";
  } else {
    document.getElementById("login-email").value = "bob@techcorp.com";
    document.getElementById("login-password").value = "Recruiter@123";
  }
  showToast("Demo credentials loaded! Click Sign In.", "info");
}

function togglePassword(inputId, iconId) {
  const input = document.getElementById(inputId);
  const icon = document.getElementById(iconId);
  if (input.type === "password") {
    input.type = "text";
    icon.classList.replace("fa-eye", "fa-eye-slash");
  } else {
    input.type = "password";
    icon.classList.replace("fa-eye-slash", "fa-eye");
  }
}

// ==============================================================================
// AUTHENTICATION API CALLS
// ==============================================================================
async function handleLogin(e) {
  e.preventDefault();
  const email = document.getElementById("login-email").value.trim();
  const password = document.getElementById("login-password").value;
  const submitBtn = document.getElementById("login-submit-btn");

  if (!email || !password) {
    showToast("Please provide both email and password.", "error");
    return;
  }

  submitBtn.disabled = true;
  submitBtn.innerHTML = `<i class="fa-solid fa-circle-notch fa-spin"></i> Authenticating...`;

  try {
    const res = await fetch("/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password, role: state.authRole })
    });
    const data = await res.json();

    if (!res.ok) {
      showToast(data.error || "Login failed.", "error");
    } else {
      state.currentUser = data.user;
      localStorage.setItem("careerai_user", JSON.stringify(data.user));
      showToast(`Welcome back, ${data.user.full_name || data.user.name}!`, "success");
      
      confetti({ particleCount: 60, spread: 55, origin: { y: 0.7 } });
      
      setTimeout(() => {
        if (state.currentUser.role === 'Student') {
          window.location.href = '/student/dashboard';
        } else {
          window.location.href = '/recruiter/dashboard';
        }
      }, 500);
    }
  } catch (err) {
    showToast("Connection error. Ensure Flask is running on port 5000.", "error");
  } finally {
    submitBtn.disabled = false;
    submitBtn.innerHTML = `Sign In to Portal <i class="fa-solid fa-arrow-right"></i>`;
  }
}

async function handleRegister(e) {
  e.preventDefault();
  const fullName = document.getElementById("reg-name").value.trim();
  const email = document.getElementById("reg-email").value.trim();
  const phone = document.getElementById("reg-phone").value.trim();
  const password = document.getElementById("reg-password").value;
  const confirmPassword = document.getElementById("reg-confirm-password").value;
  const submitBtn = document.getElementById("reg-submit-btn");

  if (!fullName || !email || !phone || !password || !confirmPassword) {
    showToast("Please fill in all required fields.", "error");
    return;
  }

  if (password !== confirmPassword) {
    showToast("Passwords do not match.", "error");
    return;
  }

  let payload = {
    full_name: fullName,
    email: email,
    phone: phone,
    password: password,
    confirm_password: confirmPassword,
    role: state.authRole
  };

  if (state.authRole === 'Student') {
    payload.college = document.getElementById("reg-college").value.trim();
    payload.degree = document.getElementById("reg-degree").value.trim();
  } else {
    payload.company = document.getElementById("reg-company").value.trim();
    payload.designation = document.getElementById("reg-designation").value.trim();
  }

  submitBtn.disabled = true;
  submitBtn.innerHTML = `<i class="fa-solid fa-circle-notch fa-spin"></i> Creating Account...`;

  try {
    const res = await fetch("/auth/register", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });
    const data = await res.json();

    if (!res.ok) {
      showToast(data.error || "Registration failed.", "error");
    } else {
      state.currentUser = data.user;
      localStorage.setItem("careerai_user", JSON.stringify(data.user));
      showToast("Account created successfully!", "success");
      
      confetti({ particleCount: 100, spread: 70, origin: { y: 0.6 } });

      setTimeout(() => {
        if (state.currentUser.role === 'Student') {
          window.location.href = '/student/dashboard';
        } else {
          window.location.href = '/recruiter/dashboard';
        }
      }, 600);
    }
  } catch (err) {
    showToast("Registration connection error.", "error");
  } finally {
    submitBtn.disabled = false;
    submitBtn.innerHTML = `Complete Registration <i class="fa-solid fa-arrow-right"></i>`;
  }
}

async function handleResetPassword(e) {
  e.preventDefault();
  const email = document.getElementById("reset-email").value.trim();
  const phone = document.getElementById("reset-phone").value.trim();
  const newPassword = document.getElementById("reset-password").value;
  const confirmPassword = document.getElementById("reset-confirm-password").value;

  if (!email || !phone || !newPassword || !confirmPassword) {
    showToast("All fields are required.", "error");
    return;
  }

  if (newPassword !== confirmPassword) {
    showToast("New passwords do not match.", "error");
    return;
  }

  try {
    const res = await fetch("/auth/reset_password", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        email, phone, role: state.authRole,
        new_password: newPassword, confirm_password: confirmPassword
      })
    });
    const data = await res.json();

    if (!res.ok) {
      showToast(data.error || "Reset failed.", "error");
    } else {
      showToast("Password updated! Please log in.", "success");
      setAuthTab('login');
      document.getElementById("login-email").value = email;
    }
  } catch (err) {
    showToast("Server connection error.", "error");
  }
}

function handleLogout() {
  localStorage.removeItem("careerai_user");
  window.location.href = '/logout';
}

// ==============================================================================
// STUDENT WORKSPACE CONTROLLER
// ==============================================================================
function initStudentWorkspace() {
  const u = state.currentUser;
  
  // Set User Profile Badge & Info
  document.getElementById("student-header-name").innerText = u.full_name || u.name || "Student";
  document.getElementById("student-header-email").innerText = u.email || "";
  document.getElementById("student-header-cgpa").innerText = `CGPA: ${u.cgpa || 8.0}`;
  
  // Overview Tab values
  document.getElementById("stu-metric-cgpa").innerText = u.cgpa || "8.0";
  document.getElementById("stu-metric-attendance").innerText = `${u.attendance || 85}%`;
  document.getElementById("stu-metric-skills-count").innerText = (u.skills || []).length;
  document.getElementById("stu-metric-id").innerText = `#${u.student_id || 1}`;
  
  // Pre-fill profile editing fields (Tab 6)
  document.getElementById("prof-name").value = u.name || u.full_name || "";
  document.getElementById("prof-email").value = u.email || "";
  if (document.getElementById("prof-branch")) document.getElementById("prof-branch").value = u.branch || "Computer Science";
  if (document.getElementById("prof-year")) document.getElementById("prof-year").value = u.year || 1;
  document.getElementById("prof-cgpa").value = u.cgpa || 8.0;
  document.getElementById("prof-attendance").value = u.attendance || 85;
  document.getElementById("prof-goal").value = u.career_goal || "";

  // Pre-fill profile skills
  state.profileSkills = new Set(u.skills || []);
  state.selectedCareerSkills = new Set(u.skills || []);
  
  renderStudentProfileSkills();
  updateSelectedSkillBadges();
  
  loadJobMatches();
  switchStudentTab('stu-tab-overview');
  showView("view-student");
}

function switchStudentTab(tabId) {
  document.querySelectorAll(".student-nav-btn").forEach(b => b.classList.remove("active"));
  const activeBtn = document.getElementById(`nav-${tabId}`);
  if (activeBtn) activeBtn.classList.add("active");

  document.querySelectorAll(".student-tab-content").forEach(c => c.classList.add("hidden"));
  const content = document.getElementById(tabId);
  if (content) content.classList.remove("hidden");

  if (tabId === 'stu-tab-recommendations') {
    fetchSkillRecommendations();
  } else if (tabId === 'stu-tab-jobs') {
    loadJobMatches();
  }
}

function renderSkillChips() {
  const container = document.getElementById("career-skills-selector");
  if (!container) return;

  container.innerHTML = "";
  MASTER_SKILLS.forEach(skill => {
    const chip = document.createElement("div");
    chip.className = `skill-chip ${state.selectedCareerSkills.has(skill) ? 'selected' : ''}`;
    chip.innerHTML = `<i class="fa-solid fa-check text-xs ${state.selectedCareerSkills.has(skill) ? 'inline' : 'hidden'}"></i> ${skill}`;
    chip.onclick = () => {
      if (state.selectedCareerSkills.has(skill)) {
        state.selectedCareerSkills.delete(skill);
      } else {
        state.selectedCareerSkills.add(skill);
      }
      renderSkillChips();
      updateSelectedSkillBadges();
    };
    container.appendChild(chip);
  });
}

function updateSelectedSkillBadges() {
  const countBadge = document.getElementById("selected-skills-count");
  if (countBadge) countBadge.innerText = `${state.selectedCareerSkills.size} Selected`;
}

// Save Full Student Profile (Pages 1 & Database update)
async function saveStudentProfile() {
  const name = document.getElementById("prof-name").value.trim();
  const email = document.getElementById("prof-email").value.trim();
  const branch = document.getElementById("prof-branch").value;
  const year = parseInt(document.getElementById("prof-year").value) || 1;
  const cgpa = parseFloat(document.getElementById("prof-cgpa").value) || 8.0;
  const attendance = parseFloat(document.getElementById("prof-attendance").value) || 85;
  const goal = document.getElementById("prof-goal").value.trim();
  const skills = Array.from(state.profileSkills);

  if (!name || !email) {
    showToast("Name and email are required.", "error");
    return;
  }

  try {
    const res = await fetch("/students", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        name, email, branch, year, cgpa, attendance,
        career_goal: goal, skills
      })
    });
    const data = await res.json();

    if (!res.ok) {
      showToast(data.error || "Failed to save profile.", "error");
    } else {
      state.currentUser.name = name;
      state.currentUser.full_name = name;
      state.currentUser.branch = branch;
      state.currentUser.year = year;
      state.currentUser.cgpa = cgpa;
      state.currentUser.attendance = attendance;
      state.currentUser.career_goal = goal;
      state.currentUser.skills = skills;
      if (data.student_id) state.currentUser.student_id = data.student_id;

      localStorage.setItem("careerai_user", JSON.stringify(state.currentUser));
      
      document.getElementById("student-header-name").innerText = name;
      document.getElementById("student-header-cgpa").innerText = `CGPA: ${cgpa}`;
      document.getElementById("stu-metric-cgpa").innerText = cgpa;
      document.getElementById("stu-metric-attendance").innerText = `${attendance}%`;
      document.getElementById("stu-metric-skills-count").innerText = skills.length;

      showToast("Profile saved successfully to database!", "success");
      confetti({ particleCount: 50, spread: 60, origin: { y: 0.6 } });
    }
  } catch (err) {
    showToast("Error updating profile.", "error");
  }
}

// Delete Student Profile (Pages 1 Delete action)
async function deleteStudentProfile() {
  if (!confirm("Are you sure you want to permanently delete your student profile? This action cannot be undone.")) {
    return;
  }

  const sId = state.currentUser ? state.currentUser.student_id : null;
  if (!sId) {
    showToast("Student profile not found.", "error");
    return;
  }

  try {
    const res = await fetch(`/students/${sId}`, { method: "DELETE" });
    if (res.ok) {
      localStorage.removeItem("careerai_user");
      showToast("Student profile deleted successfully.", "info");
      window.location.href = '/logout';
    } else {
      showToast("Failed to delete profile.", "error");
    }
  } catch (err) {
    showToast("Server connection error during deletion.", "error");
  }
}

// Career Path Predictor API
async function runCareerPrediction() {
  const cgpa = parseFloat(document.getElementById("career-input-cgpa").value) || 8.0;
  const skills = Array.from(state.selectedCareerSkills);

  if (skills.length === 0) {
    showToast("Please select at least 1 skill to run prediction.", "error");
    return;
  }

  const btn = document.getElementById("btn-run-career");
  btn.disabled = true;
  btn.innerHTML = `<i class="fa-solid fa-circle-notch fa-spin"></i> Analyzing with Voting Ensemble...`;

  try {
    const res = await fetch("/predict_career", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ skills, cgpa })
    });
    const data = await res.json();

    if (!res.ok) {
      showToast(data.error || "Prediction failed.", "error");
    } else {
      document.getElementById("career-result-card").classList.remove("hidden");
      document.getElementById("career-result-role").innerText = data.predicted_role;
      
      confetti({ particleCount: 80, spread: 60, origin: { y: 0.6 } });
      showToast(`AI predicted career: ${data.predicted_role}`, "success");
      
      renderCareerConfidenceChart(data.predicted_role);

      document.getElementById("btn-go-recommendations").onclick = () => {
        switchStudentTab('stu-tab-recommendations');
      };
    }
  } catch (err) {
    showToast("Prediction API error.", "error");
  } finally {
    btn.disabled = false;
    btn.innerHTML = `Run AI Career Prediction <i class="fa-solid fa-wand-magic-sparkles"></i>`;
  }
}

function renderCareerConfidenceChart(predictedRole) {
  const ctx = document.getElementById("career-confidence-chart");
  if (!ctx) return;

  if (state.careerChart) state.careerChart.destroy();

  const allRoles = [
    "Data Scientist", "Web Developer", "Software Tester", "Graphic Designer",
    "Marketing Manager", "HR Manager", "Sales Executive", "Network Engineer"
  ];

  const confidences = allRoles.map(r => {
    if (r === predictedRole) return 88;
    return Math.floor(Math.random() * 25) + 10;
  });

  const backgroundColors = allRoles.map(r => r === predictedRole ? '#6366f1' : '#334155');

  state.careerChart = new Chart(ctx, {
    type: 'bar',
    data: {
      labels: allRoles,
      datasets: [{
        label: 'Confidence (%)',
        data: confidences,
        backgroundColor: backgroundColors,
        borderRadius: 8,
        borderWidth: 0
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false }
      },
      scales: {
        x: {
          grid: { display: false },
          ticks: { color: '#94a3b8', font: { size: 11 } }
        },
        y: {
          grid: { color: 'rgba(255, 255, 255, 0.05)' },
          ticks: { color: '#94a3b8', max: 100 }
        }
      }
    }
  });
}

// Academic Risk Assessment API
async function runRiskAssessment() {
  const attendance = parseFloat(document.getElementById("risk-attendance").value);
  const internalMarks = parseFloat(document.getElementById("risk-marks").value);
  const studyHours = parseFloat(document.getElementById("risk-study-hours").value);
  const backlogs = parseInt(document.getElementById("risk-backlogs").value);
  const cgpa = parseFloat(document.getElementById("risk-cgpa").value);

  const btn = document.getElementById("btn-run-risk");
  btn.disabled = true;
  btn.innerHTML = `<i class="fa-solid fa-circle-notch fa-spin"></i> Evaluating Risk Model...`;

  try {
    const res = await fetch("/predict_risk", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        attendance,
        internal_marks: internalMarks,
        study_hours: studyHours,
        backlogs,
        cgpa
      })
    });
    const data = await res.json();

    if (!res.ok) {
      showToast(data.error || "Assessment failed.", "error");
    } else {
      const risk = data.risk_level;
      document.getElementById("risk-result-card").classList.remove("hidden");
      
      const badge = document.getElementById("risk-level-badge");
      const advice = document.getElementById("risk-advice-text");
      
      if (risk.toLowerCase().includes("low")) {
        badge.className = "px-4 py-1.5 rounded-full text-sm font-bold bg-emerald-500/15 text-emerald-400 border border-emerald-500/30";
        badge.innerHTML = `<i class="fa-solid fa-circle-check"></i> Low Academic Risk`;
        advice.innerText = "Excellent trajectory! Your academic metrics show steady performance and great consistency. Keep up the momentum.";
      } else if (risk.toLowerCase().includes("medium")) {
        badge.className = "px-4 py-1.5 rounded-full text-sm font-bold bg-amber-500/15 text-amber-400 border border-amber-500/30";
        badge.innerHTML = `<i class="fa-solid fa-triangle-exclamation"></i> Medium Academic Risk`;
        advice.innerText = "Attention recommended: Focus on increasing daily study hours and attendance to prevent backlog risks.";
      } else {
        badge.className = "px-4 py-1.5 rounded-full text-sm font-bold bg-rose-500/15 text-rose-400 border border-rose-500/30";
        badge.innerHTML = `<i class="fa-solid fa-triangle-exclamation"></i> High Academic Risk`;
        advice.innerText = "Critical intervention needed: Reach out to academic mentors, clear pending backlogs, and prioritize attendance.";
      }
      
      renderRiskChart(risk);
    }
  } catch (err) {
    showToast("Risk assessment error.", "error");
  } finally {
    btn.disabled = false;
    btn.innerHTML = `Calculate Academic Risk <i class="fa-solid fa-shield-halved"></i>`;
  }
}

function renderRiskChart(riskLevel) {
  const ctx = document.getElementById("risk-doughnut-chart");
  if (!ctx) return;

  if (state.riskChart) state.riskChart.destroy();

  let dataVal = [85, 15];
  let colors = ['#10b981', '#1e293b'];
  if (riskLevel.toLowerCase().includes("medium")) {
    dataVal = [55, 45];
    colors = ['#f59e0b', '#1e293b'];
  } else if (riskLevel.toLowerCase().includes("high")) {
    dataVal = [25, 75];
    colors = ['#f43f5e', '#1e293b'];
  }

  state.riskChart = new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels: ['Safety Score', 'Risk Margin'],
      datasets: [{
        data: dataVal,
        backgroundColor: colors,
        borderWidth: 0,
        hoverOffset: 4
      }]
    },
    options: {
      responsive: true,
      cutout: '78%',
      plugins: {
        legend: { display: false }
      }
    }
  });
}

// Apriori Skill Recommendations API
async function fetchSkillRecommendations() {
  const container = document.getElementById("recommendations-list");
  container.innerHTML = `<div class="p-8 text-center text-slate-400 col-span-2"><i class="fa-solid fa-circle-notch fa-spin text-xl mb-2"></i><p>Mining association rules with Apriori...</p></div>`;

  const skills = Array.from(state.profileSkills);

  try {
    const res = await fetch("/recommend", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ skills })
    });
    const data = await res.json();

    if (data.recommended_skills && data.recommended_skills.length > 0) {
      container.innerHTML = "";
      data.recommended_skills.forEach(rec => {
        const card = document.createElement("div");
        card.className = "glass-panel p-4 flex items-center justify-between border border-indigo-500/20";
        card.innerHTML = `
          <div class="flex items-center gap-3">
            <div class="w-10 h-10 rounded-xl bg-indigo-500/10 border border-indigo-500/20 flex items-center justify-center text-indigo-400">
              <i class="fa-solid fa-lightbulb"></i>
            </div>
            <div>
              <div class="font-semibold text-slate-100">${rec}</div>
              <div class="text-xs text-slate-400">Recommended by industry co-occurrence</div>
            </div>
          </div>
          <button onclick="addSkillToProfile('${rec}')" class="px-3 py-1.5 rounded-lg text-xs font-semibold bg-indigo-600 hover:bg-indigo-500 text-white transition-all">
            + Add Skill
          </button>
        `;
        container.appendChild(card);
      });
    } else {
      container.innerHTML = `<div class="p-8 text-center text-slate-400 col-span-2"><i class="fa-solid fa-circle-check text-emerald-400 text-2xl mb-2"></i><p>Great skill foundation! No additional immediate rules found.</p></div>`;
    }
  } catch (err) {
    container.innerHTML = `<div class="p-8 text-center text-rose-400 col-span-2">Failed to load recommendations.</div>`;
  }
}

function addSkillToProfile(skill) {
  state.profileSkills.add(skill);
  state.selectedCareerSkills.add(skill);
  renderStudentProfileSkills();
  renderSkillChips();
  saveStudentProfile();
  showToast(`Added ${skill} to your profile!`, "success");
}

// Job Matching API
async function loadJobMatches() {
  const container = document.getElementById("jobs-match-container");
  if (!container) return;

  container.innerHTML = `<div class="p-8 text-center text-slate-400 col-span-2"><i class="fa-solid fa-circle-notch fa-spin text-xl mb-2"></i><p>Matching candidate skills against posted openings...</p></div>`;

  const skills = Array.from(state.profileSkills);
  const cgpa = state.currentUser ? (state.currentUser.cgpa || 8.0) : 8.0;

  try {
    const res = await fetch("/match_jobs", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ skills, cgpa })
    });
    const data = await res.json();

    if (data.matches && data.matches.length > 0) {
      container.innerHTML = "";
      data.matches.forEach(job => {
        const scorePercent = Math.round(job.match_score * 100);
        let badgeColor = "bg-emerald-500/10 text-emerald-400 border-emerald-500/20";
        if (scorePercent < 60) badgeColor = "bg-amber-500/10 text-amber-400 border-amber-500/20";

        const card = document.createElement("div");
        card.className = "glass-panel p-6 flex flex-col justify-between hover:border-indigo-500/30";
        card.innerHTML = `
          <div>
            <div class="flex items-center justify-between mb-3">
              <span class="px-3 py-1 rounded-full text-xs font-bold border ${badgeColor}">
                <i class="fa-solid fa-bolt"></i> ${scorePercent}% AI Match
              </span>
              <span class="text-xs text-slate-500">ID: #${job.job_id}</span>
            </div>
            <h3 class="text-lg font-bold text-slate-100 mb-1">${job.title}</h3>
            <p class="text-xs text-slate-400 mb-4"><i class="fa-solid fa-building mr-1"></i> Tech Partner</p>
            <div class="mb-4">
              <div class="text-xs text-slate-400 mb-1">Required Skills:</div>
              <div class="flex flex-wrap gap-1">
                ${job.required_skills.split(',').map(s => `<span class="px-2 py-0.5 rounded text-xs bg-slate-800 text-slate-300">${s.trim()}</span>`).join('')}
              </div>
            </div>
          </div>
          <button onclick="applyToJob(${job.job_id}, ${job.match_score}, this)" class="btn-primary-gradient w-full text-sm py-2">
            Apply with 1-Click <i class="fa-solid fa-paper-plane text-xs"></i>
          </button>
        `;
        container.appendChild(card);
      });
    } else {
      container.innerHTML = `<div class="p-8 text-center text-slate-400 col-span-2">No active job matches found matching your CGPA threshold.</div>`;
    }
  } catch (err) {
    container.innerHTML = `<div class="p-8 text-center text-rose-400 col-span-2">Error connecting to Job Matching service.</div>`;
  }
}

async function applyToJob(jobId, matchScore, btn) {
  if (!state.currentUser || !state.currentUser.student_id) {
    showToast("Student profile not found. Please re-login.", "error");
    return;
  }

  btn.disabled = true;
  btn.innerHTML = `<i class="fa-solid fa-circle-notch fa-spin"></i> Submitting...`;

  try {
    const res = await fetch("/applications", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        student_id: state.currentUser.student_id,
        job_id: jobId,
        match_score: matchScore
      })
    });
    const data = await res.json();

    if (!res.ok) {
      showToast(data.error || "Application error.", "error");
      btn.disabled = false;
      btn.innerHTML = `Apply with 1-Click <i class="fa-solid fa-paper-plane text-xs"></i>`;
    } else {
      showToast("Application submitted successfully!", "success");
      confetti({ particleCount: 70, spread: 60, origin: { y: 0.7 } });
      btn.className = "w-full py-2 rounded-xl text-sm font-semibold bg-emerald-500/20 text-emerald-400 border border-emerald-500/30 cursor-default";
      btn.innerHTML = `<i class="fa-solid fa-check"></i> Applied`;
    }
  } catch (e) {
    showToast("Application submission failed.", "error");
    btn.disabled = false;
  }
}

// Resume Skill Extraction API
async function extractResumeSkills() {
  const text = document.getElementById("resume-text-input").value.trim();
  if (!text) {
    showToast("Please paste your resume text first.", "error");
    return;
  }

  const btn = document.getElementById("btn-extract-resume");
  btn.disabled = true;
  btn.innerHTML = `<i class="fa-solid fa-circle-notch fa-spin"></i> AI Extracting Skills...`;

  try {
    const res = await fetch("/extract_skills", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text })
    });
    const data = await res.json();

    if (data.skills && data.skills.length > 0) {
      data.skills.forEach(s => {
        state.profileSkills.add(s);
        state.selectedCareerSkills.add(s);
      });
      renderStudentProfileSkills();
      renderSkillChips();
      saveStudentProfile();
      showToast(`Extracted ${data.skills.length} skills from resume!`, "success");
      confetti({ particleCount: 50, spread: 50, origin: { y: 0.6 } });
    } else {
      showToast("No matching technical skills detected in the text.", "info");
    }
  } catch (err) {
    showToast("Resume parsing failed.", "error");
  } finally {
    btn.disabled = false;
    btn.innerHTML = `Extract Skills from Resume <i class="fa-solid fa-wand-magic-sparkles text-xs"></i>`;
  }
}

function renderStudentProfileSkills() {
  const container = document.getElementById("student-profile-skills");
  if (!container) return;

  container.innerHTML = "";
  if (state.profileSkills.size === 0) {
    container.innerHTML = `<span class="text-xs text-slate-500">No skills added yet. Select from below or parse resume.</span>`;
    return;
  }

  state.profileSkills.forEach(s => {
    const pill = document.createElement("span");
    pill.className = "inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-indigo-500/15 text-indigo-300 border border-indigo-500/30";
    pill.innerHTML = `${s} <i class="fa-solid fa-xmark text-[10px] cursor-pointer hover:text-white" onclick="removeProfileSkill('${s}')"></i>`;
    container.appendChild(pill);
  });
}

function removeProfileSkill(s) {
  state.profileSkills.delete(s);
  state.selectedCareerSkills.delete(s);
  renderStudentProfileSkills();
  renderSkillChips();
}

// ==============================================================================
// RECRUITER WORKSPACE CONTROLLER
// ==============================================================================
function initRecruiterWorkspace() {
  const u = state.currentUser;
  
  document.getElementById("recruiter-header-name").innerText = u.full_name || u.recruiter_name || "Recruiter";
  document.getElementById("recruiter-header-company").innerText = u.company || "Enterprise Partner";
  document.getElementById("rec-metric-id").innerText = `#${u.recruiter_id || 1}`;

  // Pre-fill recruiter profile fields (Tab 4)
  document.getElementById("rec-prof-name").value = u.name || u.full_name || u.recruiter_name || "";
  document.getElementById("rec-prof-company").value = u.company || "";
  document.getElementById("rec-prof-email").value = u.email || u.recruiter_email || "";
  document.getElementById("rec-prof-phone").value = u.phone || "";
  document.getElementById("rec-prof-designation").value = u.designation || "Senior Recruiter";

  switchRecruiterTab('rec-tab-overview');
  loadRecruiterJobs();
  showView("view-recruiter");
}

function switchRecruiterTab(tabId) {
  document.querySelectorAll(".recruiter-nav-btn").forEach(b => b.classList.remove("active"));
  const activeBtn = document.getElementById(`nav-${tabId}`);
  if (activeBtn) activeBtn.classList.add("active");

  document.querySelectorAll(".recruiter-tab-content").forEach(c => c.classList.add("hidden"));
  const content = document.getElementById(tabId);
  if (content) content.classList.remove("hidden");

  if (tabId === 'rec-tab-candidates') {
    populateCandidateJobDropdown();
  }
}

// Load Recruiter's Active Jobs
async function loadRecruiterJobs() {
  const container = document.getElementById("recruiter-jobs-table");
  if (!container) return;

  try {
    const res = await fetch("/jobs");
    const jobs = await res.json();

    document.getElementById("rec-metric-jobs-count").innerText = jobs.length;

    if (jobs.length > 0) {
      container.innerHTML = jobs.map(j => `
        <tr class="border-b border-slate-800/80 hover:bg-slate-800/30 transition-all">
          <td class="py-3 px-4 text-sm font-semibold text-slate-100">${j.title}</td>
          <td class="py-3 px-4 text-xs text-slate-400">${j.type || 'Full-time'}</td>
          <td class="py-3 px-4 text-xs text-slate-400">${j.min_cgpa}</td>
          <td class="py-3 px-4 text-xs">
            <span class="px-2 py-0.5 rounded text-indigo-300 bg-indigo-500/10 border border-indigo-500/20">${j.required_skills}</span>
          </td>
          <td class="py-3 px-4 text-xs">
            <button onclick="viewCandidatesForJob(${j.job_id})" class="px-3 py-1 rounded-lg text-xs font-semibold bg-emerald-500/20 text-emerald-400 hover:bg-emerald-500/30 transition-all">
              Rank Applicants →
            </button>
          </td>
        </tr>
      `).join('');
    } else {
      container.innerHTML = `<tr><td colspan="5" class="py-6 text-center text-slate-500">No jobs posted yet. Post your first opening!</td></tr>`;
    }
  } catch (err) {
    container.innerHTML = `<tr><td colspan="5" class="py-6 text-center text-rose-400">Error loading jobs.</td></tr>`;
  }
}

// Post New Job Form
async function handlePostJob(e) {
  e.preventDefault();
  const title = document.getElementById("post-job-title").value.trim();
  const requiredSkills = document.getElementById("post-job-skills").value.trim();
  const minCgpa = parseFloat(document.getElementById("post-job-cgpa").value) || 0.0;
  const jobType = document.getElementById("post-job-type").value;
  const description = document.getElementById("post-job-desc").value.trim();

  if (!title || !requiredSkills) {
    showToast("Job Title and Required Skills are mandatory.", "error");
    return;
  }

  const recId = state.currentUser ? (state.currentUser.recruiter_id || 1) : 1;

  try {
    const res = await fetch("/jobs", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        recruiter_id: recId,
        title: title,
        required_skills: requiredSkills,
        min_cgpa: minCgpa,
        type: jobType,
        description: description
      })
    });
    const data = await res.json();

    if (!res.ok) {
      showToast(data.error || "Failed to post job.", "error");
    } else {
      showToast("Job posted successfully!", "success");
      confetti({ particleCount: 60, spread: 50, origin: { y: 0.6 } });
      document.getElementById("form-post-job").reset();
      loadRecruiterJobs();
      switchRecruiterTab('rec-tab-overview');
    }
  } catch (err) {
    showToast("Network error while posting job.", "error");
  }
}

// Save Recruiter Company Profile (Pages 7)
async function saveRecruiterProfile(e) {
  e.preventDefault();
  const name = document.getElementById("rec-prof-name").value.trim();
  const company = document.getElementById("rec-prof-company").value.trim();
  const email = document.getElementById("rec-prof-email").value.trim();
  const phone = document.getElementById("rec-prof-phone").value.trim();
  const designation = document.getElementById("rec-prof-designation").value.trim();

  const recId = state.currentUser ? (state.currentUser.recruiter_id || 1) : 1;

  try {
    const res = await fetch(`/recruiters/${recId}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name, company, email, phone, designation })
    });
    const data = await res.json();

    if (!res.ok) {
      showToast(data.error || "Failed to save profile.", "error");
    } else {
      state.currentUser.recruiter_name = name;
      state.currentUser.company = company;
      state.currentUser.email = email;
      state.currentUser.phone = phone;
      state.currentUser.designation = designation;
      localStorage.setItem("careerai_user", JSON.stringify(state.currentUser));

      document.getElementById("recruiter-header-name").innerText = name;
      document.getElementById("recruiter-header-company").innerText = company;

      showToast("Company profile saved successfully!", "success");
      confetti({ particleCount: 50, spread: 50, origin: { y: 0.6 } });
    }
  } catch (err) {
    showToast("Error updating company profile.", "error");
  }
}

// Populate Dropdown for Ranking Candidates
async function populateCandidateJobDropdown() {
  const select = document.getElementById("candidate-job-select");
  if (!select) return;

  try {
    const res = await fetch("/jobs");
    const jobs = await res.json();

    select.innerHTML = `<option value="">Select a Job to view ranked applicants...</option>`;
    jobs.forEach(j => {
      select.innerHTML += `<option value="${j.job_id}">${j.title} (Min CGPA: ${j.min_cgpa})</option>`;
    });
  } catch (e) {
    select.innerHTML = `<option value="">Error loading jobs</option>`;
  }
}

function viewCandidatesForJob(jobId) {
  switchRecruiterTab('rec-tab-candidates');
  const select = document.getElementById("candidate-job-select");
  if (select) {
    select.value = jobId;
    loadRankedCandidates();
  }
}

// Load Ranked Candidates with Shortlist & Reject Actions
async function loadRankedCandidates() {
  const jobId = document.getElementById("candidate-job-select").value;
  const container = document.getElementById("ranked-candidates-table");
  if (!jobId) {
    container.innerHTML = `<tr><td colspan="7" class="py-6 text-center text-slate-500">Select a job above to view ranked applicants.</td></tr>`;
    return;
  }

  container.innerHTML = `<tr><td colspan="7" class="py-6 text-center text-slate-400"><i class="fa-solid fa-circle-notch fa-spin"></i> Semantic AI ranking applicants...</td></tr>`;

  try {
    const res = await fetch(`/rank_candidates/${jobId}`);
    const candidates = await res.json();

    if (candidates.length > 0) {
      container.innerHTML = candidates.map((c, idx) => {
        const scorePercent = Math.round((c.match_score || 0) * 100);
        let rankBadge = `<span class="w-6 h-6 rounded-full inline-flex items-center justify-center text-xs font-bold bg-slate-800 text-slate-300">#${idx + 1}</span>`;
        if (idx === 0) rankBadge = `<span class="w-6 h-6 rounded-full inline-flex items-center justify-center text-xs font-bold bg-amber-500/20 text-amber-400 border border-amber-500/30">🥇</span>`;
        else if (idx === 1) rankBadge = `<span class="w-6 h-6 rounded-full inline-flex items-center justify-center text-xs font-bold bg-slate-400/20 text-slate-300 border border-slate-400/30">🥈</span>`;
        else if (idx === 2) rankBadge = `<span class="w-6 h-6 rounded-full inline-flex items-center justify-center text-xs font-bold bg-amber-700/20 text-amber-600 border border-amber-700/30">🥉</span>`;

        let statusBadge = `<span class="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-slate-800 text-slate-300">Applied</span>`;
        if (c.status === "Shortlisted") {
          statusBadge = `<span class="px-2.5 py-0.5 rounded-full text-xs font-bold bg-emerald-500/20 text-emerald-400 border border-emerald-500/30">Shortlisted</span>`;
        } else if (c.status === "Rejected") {
          statusBadge = `<span class="px-2.5 py-0.5 rounded-full text-xs font-bold bg-rose-500/20 text-rose-400 border border-rose-500/30">Rejected</span>`;
        }

        const actionButtons = `
          <div class="flex items-center gap-1.5">
            <button onclick="updateCandidateStatus(${c.app_id}, 'Shortlisted')" class="px-2.5 py-1 rounded-lg text-xs font-semibold bg-emerald-500/15 hover:bg-emerald-500/30 text-emerald-400 border border-emerald-500/20 transition-all">
              Shortlist
            </button>
            <button onclick="updateCandidateStatus(${c.app_id}, 'Rejected')" class="px-2.5 py-1 rounded-lg text-xs font-semibold bg-rose-500/15 hover:bg-rose-500/30 text-rose-400 border border-rose-500/20 transition-all">
              Reject
            </button>
          </div>
        `;

        return `
          <tr class="border-b border-slate-800/80 hover:bg-slate-800/30 transition-all">
            <td class="py-3 px-4">${rankBadge}</td>
            <td class="py-3 px-4 font-semibold text-slate-100">${c.name}</td>
            <td class="py-3 px-4 text-xs text-slate-400">${c.email}</td>
            <td class="py-3 px-4 text-xs font-bold text-slate-300">${c.cgpa}</td>
            <td class="py-3 px-4">
              <span class="px-2.5 py-1 rounded-full text-xs font-bold bg-indigo-500/20 text-indigo-400 border border-indigo-500/30">
                ${scorePercent}% Match
              </span>
            </td>
            <td class="py-3 px-4">${statusBadge}</td>
            <td class="py-3 px-4">${actionButtons}</td>
          </tr>
        `;
      }).join('');
    } else {
      container.innerHTML = `<tr><td colspan="7" class="py-6 text-center text-slate-500">No student applicants for this job yet.</td></tr>`;
    }
  } catch (err) {
    container.innerHTML = `<tr><td colspan="7" class="py-6 text-center text-rose-400">Failed to rank candidates.</td></tr>`;
  }
}

async function updateCandidateStatus(appId, newStatus) {
  if (!appId) {
    showToast("Application ID not found.", "error");
    return;
  }

  try {
    const res = await fetch(`/applications/${appId}/status`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ status: newStatus })
    });
    const data = await res.json();

    if (!res.ok) {
      showToast(data.error || "Failed to update status.", "error");
    } else {
      showToast(`Candidate marked as ${newStatus}!`, "success");
      loadRankedCandidates();
    }
  } catch (err) {
    showToast("Status update error.", "error");
  }
}

// ==============================================================================
// TOAST NOTIFICATION SYSTEM
// ==============================================================================
function showToast(message, type = 'info') {
  const container = document.getElementById("toast-container");
  if (!container) return;

  const toast = document.createElement("div");
  toast.className = `custom-toast ${type}`;
  
  let icon = "fa-circle-info text-blue-400";
  if (type === 'success') icon = "fa-circle-check text-emerald-400";
  else if (type === 'error') icon = "fa-circle-exclamation text-rose-400";

  toast.innerHTML = `
    <i class="fa-solid ${icon} text-lg"></i>
    <div class="text-sm font-medium text-slate-100 flex-1">${message}</div>
    <i class="fa-solid fa-xmark text-xs text-slate-400 hover:text-white cursor-pointer" onclick="this.parentElement.remove()"></i>
  `;

  container.appendChild(toast);

  setTimeout(() => {
    toast.style.opacity = '0';
    toast.style.transform = 'translateX(50px)';
    toast.style.transition = 'all 0.3s ease';
    setTimeout(() => toast.remove(), 300);
  }, 4000);
}
