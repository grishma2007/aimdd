import os
import re
import io

# Master skills list
MASTER_TECH_SKILLS = [
    # Languages
    "python", "java", "c++", "c", "c#", "javascript", "typescript", "php", "ruby", "swift",
    "kotlin", "go", "rust", "r", "scala", "dart", "sql", "html", "css", "bash", "shell",
    # Frameworks & Web
    "react", "react.js", "reactjs", "node.js", "nodejs", "express", "express.js", "expressjs",
    "angular", "vue", "vue.js", "django", "flask", "fastapi", "spring", "spring boot",
    "next.js", "nextjs", "streamlit", "bootstrap", "tailwind", "rest", "rest api", "rest apis", "graphql",
    # Data & ML / AI
    "pandas", "numpy", "matplotlib", "seaborn", "scikit-learn", "tensorflow", "keras", "pytorch",
    "machine learning", "deep learning", "nlp", "natural language processing", "computer vision",
    "opencv", "mediapipe", "data analysis", "data science", "llm", "genai", "generative ai",
    "transformers", "hugging face", "langchain", "prompt engineering", "power bi", "tableau", "excel",
    # Databases & Cloud / DevOps
    "mongodb", "mysql", "postgresql", "sqlite", "nosql", "redis", "firebase",
    "aws", "azure", "gcp", "docker", "kubernetes", "git", "github", "gitlab", "ci/cd", "linux"
]

def load_skills_master():
    csv_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'skills_master.csv')
    try:
        with open(csv_path, 'r', encoding='utf-8') as f:
            content = f.read().strip()
        custom = [s.strip().lower() for s in content.split(',') if s.strip()]
        combined = list(set(MASTER_TECH_SKILLS + custom))
        return combined
    except Exception:
        return MASTER_TECH_SKILLS

MASTER_SKILLS = load_skills_master()

SOFT_SKILLS_MAP = {
    "leadership": ["leadership", "leadership & coordination", "team leadership", "coordination"],
    "teamwork": ["teamwork", "collaborative teamwork", "collaboration", "team player"],
    "problem solving": ["problem solving", "problem-solving", "troubleshooting"],
    "analytical thinking": ["analytical thinking", "analytical", "critical thinking"],
    "communication": ["communication", "verbal communication", "written communication", "presentation"],
    "adaptability": ["adaptability", "adaptibility", "flexibility"],
    "time management": ["time management", "time & priority management", "punctuality", "organization"],
    "creativity": ["creativity", "innovative", "innovation"],
    "work ethic": ["work ethic", "reliability", "dedication", "self-motivated", "initiative"]
}

# Strong section header keywords — matches with or without prefixes like |, #, *, etc.
SECTION_HEADER_MAP = {
    'summary':         r'^(summary|profile|personal\s*profile|objective|career\s*objective|about\s*me|professional\s*(summary|profile)|overview)\s*$',
    'skills':          r'^(skills?|technical\s*skills?|core\s*(competenc\w*|skills?)|technologies?|tools?\s*&?\s*technologies?|expertise|key\s*skills?)\s*$',
    'soft_skills':     r'^(soft\s*skills?|interpersonal\s*skills?|behavioral\s*skills?)\s*$',
    'projects':        r'^(projects?|personal\s*projects?|academic\s*projects?|portfolio|key\s*projects?)\s*$',
    'experience':      r'^(experience|work\s*(experience|history)|professional\s*(experience|background)|employment\s*(history)?|internship[s]?)\s*$',
    'education':       r'^(education|academic\s*(background|qualifications?)?|qualifications?|degrees?|schooling)\s*$',
    'certifications':  r'^(certifications?|certificates?|certifictaes?|training|courses?|workshops?.*|awards?.*|achievements?)\s*$',
    'achievements':    r'^(achievements?|accomplishments?|honors?|awards?|recognitions?|extra[\s-]*curricular)\s*$',
    'contact':         r'^(contact|contact\s*info(rmation)?|personal\s*details?)\s*$',
}

DEGREE_RE = re.compile(
    r'\b(b\.?tech|b\.?e\.?|bachelor\s+of\s+(technology|engineering|science|arts|commerce|computer\s+applications)|'
    r'b\.?sc|b\.?com|b\.?a\.?|m\.?tech|m\.?e\.?|m\.?sc|mba|ph\.?d|'
    r'diploma|associate|b\.?c\.?a\.?|m\.?c\.?a\.?|'
    r'10th|12th|hsc|ssc|cbse|icse|std\.?\s*\d+)\b',
    re.IGNORECASE
)

INSTITUTION_RE = re.compile(
    r'\b(university|college|institute|school|iit|nit|iim|academy|polytechnic|international)\b',
    re.IGNORECASE
)

GPA_RE = re.compile(r'(?:cgpa|gpa|percentage|marks)[:\s]*(\d+\.?\d*)', re.IGNORECASE)
YEAR_RE = re.compile(r'\b(20\d{2}|19\d{2})\b')
GRADUATION_RE = re.compile(r'(?:expected\s+)?(?:graduat\w*|passing)[:\s]*(\d{4})', re.IGNORECASE)
DATE_RANGE_RE = re.compile(
    r'(?:(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s*)?\d{4}'
    r'\s*[-–—to]+\s*'
    r'(?:(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s*)?\d{4}'
    r'|(?:(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s*)?\d{4}'
    r'\s*[-–—to]+\s*(?:present|current|now|ongoing)',
    re.IGNORECASE
)
GITHUB_RE   = re.compile(r'github\.com/[\w\-]+(?:/[\w\-]+)?', re.IGNORECASE)
LINKEDIN_RE = re.compile(r'linkedin\.com/in/[\w\-]+', re.IGNORECASE)
EMAIL_RE    = re.compile(r'[\w\.\+\-]+@[\w\.\-]+\.\w{2,}')
PHONE_RE    = re.compile(r'(?:\+91[\s\-]?)?[6-9]\d{9}|\(?\d{3}\)?[\s\-]?\d{3}[\s\-]?\d{4}')
URL_RE      = re.compile(r'https?://\S+|www\.\S+', re.IGNORECASE)

PROJECT_INDICATOR_RE = re.compile(
    r'\b(developed|built|created|implemented|designed|architected|made|deployed|'
    r'integrated|automated|trained|fine[\s-]tuned)\b',
    re.IGNORECASE
)


def extract_text_from_pdf(file_bytes):
    try:
        import pymupdf as fitz
    except ImportError:
        import fitz
    doc = fitz.open(stream=file_bytes, filetype="pdf")
    pages = [page.get_text() for page in doc]
    doc.close()
    return "\n".join(pages).strip()


def extract_text_from_image(file_bytes):
    try:
        import pytesseract
        from PIL import Image
        img = Image.open(io.BytesIO(file_bytes))
        return pytesseract.image_to_string(img).strip()
    except Exception:
        return None


def _clean_header_line(line):
    """Strip decorative prefix/suffix chars like | ■ ● # * — from section headers."""
    s = re.sub(r'^[\|\#\*\-=■●▪◆►•\s]+', '', line.strip())
    s = re.sub(r'[\|\#\*\-=■●▪◆►•\s]+$', '', s)
    return s.strip()


def _is_section_header(line):
    """Return section key if line is a section header, else None."""
    raw = line.strip()
    stripped = _clean_header_line(raw)
    if len(stripped) > 60 or len(stripped) < 2:
        return None
    for key, pattern in SECTION_HEADER_MAP.items():
        if re.match(pattern, stripped, re.IGNORECASE):
            return key
    return None


def split_into_sections(lines):
    """Split list of lines into ordered sections dict."""
    sections = {}
    current = 'header'
    sections[current] = []
    for line in lines:
        sec = _is_section_header(line)
        if sec:
            current = sec
            sections.setdefault(current, [])
        else:
            sections.setdefault(current, []).append(line)
    return sections


def extract_tech_skills(text):
    text_lower = text.lower()
    found = []
    for skill in MASTER_SKILLS:
        if re.search(r'(?:\b|(?<=[^a-zA-Z0-9]))' + re.escape(skill) + r'(?:\b|(?=[^a-zA-Z0-9]))', text_lower):
            found.append(skill)

    CASE_MAP = {
        'node.js':'Node.js','nodejs':'Node.js','c++':'C++','c#':'C#','html':'HTML','css':'CSS',
        'aws':'AWS','sql':'SQL','mysql':'MySQL','nosql':'NoSQL','api':'REST APIs','apis':'REST APIs',
        'rest':'REST APIs','rest api':'REST APIs','rest apis':'REST APIs',
        'mongodb':'MongoDB','postgresql':'PostgreSQL','sqlite':'SQLite',
        'javascript':'JavaScript','typescript':'TypeScript','reactjs':'React.js',
        'react.js':'React.js','react':'React.js','vuejs':'Vue.js','vue.js':'Vue.js',
        'angular':'Angular','git':'Git','github':'GitHub','gitlab':'GitLab',
        'docker':'Docker','kubernetes':'Kubernetes','tensorflow':'TensorFlow','pytorch':'PyTorch',
        'scikit-learn':'Scikit-learn','pandas':'Pandas','numpy':'NumPy','matplotlib':'Matplotlib',
        'seaborn':'Seaborn','flask':'Flask','django':'Django','fastapi':'FastAPI',
        'spring boot':'Spring Boot','java':'Java','python':'Python','r':'R','php':'PHP',
        'swift':'Swift','kotlin':'Kotlin','scala':'Scala','go':'Go','rust':'Rust',
        'linux':'Linux','bash':'Bash','excel':'Excel','power bi':'Power BI','powerbi':'Power BI',
        'tableau':'Tableau','figma':'Figma','postman':'Postman','firebase':'Firebase',
        'azure':'Azure','gcp':'GCP','opencv':'OpenCV','mediapipe':'MediaPipe',
        'express':'Express.js','express.js':'Express.js','expressjs':'Express.js',
        'nextjs':'Next.js','next.js':'Next.js','streamlit':'Streamlit',
        'machine learning':'Machine Learning','deep learning':'Deep Learning',
        'nlp':'NLP','natural language processing':'NLP','computer vision':'Computer Vision',
        'data analysis':'Data Analysis','data science':'Data Science'
    }

    results = []
    for s in found:
        formatted = CASE_MAP.get(s, s.title())
        if formatted not in results:
            results.append(formatted)
    return results


def extract_soft_skills(text):
    text_lower = text.lower()
    found = []
    for category, variants in SOFT_SKILLS_MAP.items():
        for v in variants:
            if v in text_lower:
                found.append(category.title())
                break
    return list(set(found))


def extract_contact_info(text, header_lines):
    search_text = '\n'.join(header_lines[:20]) if header_lines else text[:600]
    emails   = EMAIL_RE.findall(search_text) or EMAIL_RE.findall(text)
    phones   = PHONE_RE.findall(search_text) or PHONE_RE.findall(text)
    githubs  = GITHUB_RE.findall(search_text) or GITHUB_RE.findall(text)
    linkedins = LINKEDIN_RE.findall(search_text) or LINKEDIN_RE.findall(text)

    name = None
    for line in (header_lines or text.split('\n'))[:8]:
        line = _clean_header_line(line)
        if line and 2 < len(line) < 45 and not EMAIL_RE.search(line) \
                and not URL_RE.search(line) and not PHONE_RE.search(line) \
                and not _is_section_header(line) and not any(kw in line.lower() for kw in ['resume', 'cv', 'curriculum', 'profile']):
            name = line
            break

    return {
        'name':     name,
        'email':    emails[0]    if emails    else None,
        'phone':    phones[0]    if phones    else None,
        'github':   githubs[0]   if githubs   else None,
        'linkedin': linkedins[0] if linkedins else None,
    }


def extract_education(edu_lines, text):
    """Combine degree, college, and year into coherent education objects."""
    if not edu_lines:
        edu_lines = [l.strip() for l in text.split('\n')
                     if DEGREE_RE.search(l) or INSTITUTION_RE.search(l)]

    entries = []
    current = None

    for line in edu_lines:
        line = _clean_header_line(line)
        if not line or (URL_RE.search(line) and len(line) < 60):
            continue

        is_degree = bool(DEGREE_RE.search(line))
        is_inst   = bool(INSTITUTION_RE.search(line))
        gpa_match = GPA_RE.search(line)
        grad_match = GRADUATION_RE.search(line)
        year_match = YEAR_RE.findall(line)
        date_match = DATE_RANGE_RE.search(line)

        year_str = None
        if grad_match:
            year_str = f"Expected: {grad_match.group(1)}"
        elif date_match:
            year_str = date_match.group()
        elif len(year_match) >= 2:
            year_str = f"{min(year_match)} – {max(year_match)}"
        elif len(year_match) == 1:
            year_str = year_match[0]

        if is_degree:
            if current and current.get('degree'):
                entries.append(current)
            current = {
                'degree': line,
                'institution': None,
                'gpa': gpa_match.group(1) if gpa_match else None,
                'years': year_str
            }
        elif current:
            if is_inst and not current.get('institution'):
                current['institution'] = line
            if gpa_match and not current.get('gpa'):
                current['gpa'] = gpa_match.group(1)
            if year_str and not current.get('years'):
                current['years'] = year_str
        elif is_inst:
            # Institution line came first
            current = {
                'degree': 'Degree / Studies',
                'institution': line,
                'gpa': gpa_match.group(1) if gpa_match else None,
                'years': year_str
            }

    if current and (current.get('degree') or current.get('institution')):
        entries.append(current)

    return entries[:4]


def extract_experience(exp_lines, text):
    if not exp_lines:
        return []

    entries = []
    current = None

    for line in exp_lines:
        line = _clean_header_line(line)
        if not line:
            continue

        date_match = DATE_RANGE_RE.search(line)
        is_bullet  = line.startswith(('-', '•', '*', '▪', '◦', '>'))
        is_short   = len(line) < 100

        if date_match and is_short and not is_bullet:
            if current:
                entries.append(current)
            current = {
                'title':    line,
                'duration': date_match.group(),
                'bullets':  []
            }
        elif is_bullet and current:
            current['bullets'].append(line.lstrip('-•*▪◦> ').strip())
        elif current and not is_bullet and len(line) < 80:
            if not current.get('subtitle'):
                current['subtitle'] = line
        elif current and is_bullet is False and len(line) > 30:
            current['bullets'].append(line)

    if current:
        entries.append(current)
    return entries[:5]


def extract_projects(proj_lines, text):
    """Extract projects supporting both bullet and paragraph structures."""
    if not proj_lines:
        return []

    entries = []
    current = None

    for line in proj_lines:
        line = _clean_header_line(line)
        if not line:
            continue

        is_bullet = line.startswith(('-', '•', '*', '▪', '◦', '>'))
        gh_match  = GITHUB_RE.search(line)
        url_match = URL_RE.search(line)
        is_short  = len(line) < 85

        # Project header line: short, capitalized, not a pure link, not bullet
        if not is_bullet and is_short and re.search(r'[A-Za-z]', line) and not URL_RE.match(line) and not PROJECT_INDICATOR_RE.match(line):
            if current and (current.get('description') or current.get('github')):
                entries.append(current)
            current = {
                'name': line,
                'github': gh_match.group() if gh_match else None,
                'description': []
            }
        elif current:
            clean_desc = line.lstrip('-•*▪◦> ').strip()
            if gh_match and not current.get('github'):
                current['github'] = gh_match.group()
            elif clean_desc:
                current['description'].append(clean_desc)

    if current and (current.get('description') or current.get('github')):
        entries.append(current)

    return entries[:6]


def extract_certifications(cert_lines, text):
    entries = []
    if cert_lines:
        for line in cert_lines:
            line = _clean_header_line(line)
            clean = line.lstrip('-•*▪◦> ').strip()
            if len(clean) > 5 and not _is_section_header(line):
                entries.append(clean)
    else:
        for line in text.split('\n'):
            line = _clean_header_line(line)
            if re.search(r'\b(certif|udemy|coursera|edx|nptel|workshop)\b', line, re.IGNORECASE):
                clean = line.lstrip('-•*▪◦> ').strip()
                if 5 < len(clean) < 150:
                    entries.append(clean)
    return entries[:8]


def parse_resume_sections(text):
    """Full resume parser returning all sections with enhanced accuracy."""
    lines = [l for l in text.split('\n')]
    non_blank = [l.strip() for l in lines if l.strip()]

    sections = split_into_sections(lines)

    def get_sec(key):
        return [l.strip() for l in sections.get(key, []) if l.strip()]

    tech_skills    = [s for s in extract_tech_skills(text) if s.lower() not in ['leadership', 'communication', 'teamwork', 'sales']]
    soft_skills    = extract_soft_skills(text)
    contact        = extract_contact_info(text, get_sec('header') or non_blank[:15])
    education      = extract_education(get_sec('education'), text)
    experience     = extract_experience(get_sec('experience'), text)
    projects       = extract_projects(get_sec('projects'), text)
    certifications = extract_certifications(get_sec('certifications'), text)

    # Score calculation
    skill_score = min(100, max(25, round(len(tech_skills) * 7.5 + len(projects) * 5)))

    return {
        'contact':        contact,
        'tech_skills':    tech_skills,
        'soft_skills':    soft_skills,
        'education':      education,
        'experience':     experience,
        'projects':       projects,
        'certifications': certifications,
        'skill_score':    skill_score,
        'word_count':     len(text.split()),
        'sections_found': list(sections.keys()),
    }


def extract_skills_from_text(text):
    return parse_resume_sections(text)['tech_skills']
