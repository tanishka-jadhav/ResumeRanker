from flask import Flask, render_template, request, jsonify, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
import os
import html
import re
import uuid
import zipfile
from datetime import datetime

try:
    from pypdf import PdfReader
except ImportError:
    PdfReader = None

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.abspath(os.path.join(BASE_DIR, '..', 'frontend'))

load_dotenv(os.path.join(BASE_DIR, '.env'))

app = Flask(
    __name__,
    template_folder=os.path.join(FRONTEND_DIR, 'templates'),
    static_folder=os.path.join(FRONTEND_DIR, 'static'),
)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-me')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///resumeranker.db')
app.config['MAX_CONTENT_LENGTH'] = int(os.getenv('MAX_CONTENT_LENGTH', 16 * 1024 * 1024))
app.config['UPLOAD_FOLDER'] = os.path.join(BASE_DIR, 'uploads')
app.config['SESSION_COOKIE_SECURE'] = os.getenv('SESSION_COOKIE_SECURE', 'False').lower() == 'true'
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Strict'

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx', 'txt'}
SKILL_PATTERNS = {
    'Python': r'\bpython\b',
    'Flask': r'\bflask\b',
    'Django': r'\bdjango\b',
    'FastAPI': r'\bfastapi\b',
    'SQL': r'\bsql\b|\bmysql\b|\bpostgresql\b|\bsqlite\b',
    'JavaScript': r'\bjavascript\b',
    'React': r'\breact\b',
    'HTML': r'\bhtml5?\b',
    'CSS': r'\bcss3?\b',
    'Git': r'\bgit\b|\bgithub\b',
    'Docker': r'\bdocker\b',
    'AWS': r'\baws\b|\bamazon web services\b',
    'Azure': r'\bazure\b',
    'Machine Learning': r'\bmachine learning\b|\bscikit-learn\b|\btensorflow\b|\bpytorch\b',
    'Data Analysis': r'\bdata analysis\b|\bpandas\b|\bnumpy\b|\bpower bi\b|\bexcel\b',
    'Java': r'(?<!script)\bjava\b',
    'C++': r'\bc\+\+\b',
    'Node.js': r'\bnode\.?js\b',
    'REST API': r'\brest api\b|\brestful\b|\bapi development\b',
    'MongoDB': r'\bmongodb\b',
    'PostgreSQL': r'\bpostgresql\b|\bpostgres\b',
    'MySQL': r'\bmysql\b',
    'Linux': r'\blinux\b',
    'Kubernetes': r'\bkubernetes\b|\bk8s\b',
    'CI/CD': r'\bci/cd\b|\bcontinuous integration\b|\bcontinuous delivery\b|\bjenkins\b|\bgithub actions\b',
    'Testing': r'\bpytest\b|\bunit testing\b|\bunittest\b|\bselenium\b|\btesting\b',
    'Communication': r'\bcommunication\b|\bcollaboration\b|\bstakeholder\b',
}
EDUCATION_KEYWORDS = (
    'b.tech', 'bachelor', 'master', 'mca', 'bca', 'b.sc', 'm.sc',
    'degree', 'university', 'college', 'graduation'
)
SECTION_PATTERNS = {
    'Summary': ('summary', 'profile', 'objective', 'professional summary'),
    'Skills': ('skills', 'technical skills', 'core competencies'),
    'Experience': ('experience', 'work history', 'employment history', 'professional experience'),
    'Education': ('education', 'academic background', 'qualification'),
    'Projects': ('projects', 'project experience', 'key projects'),
    'Certifications': ('certifications', 'certificates', 'licenses'),
    'Achievements': ('achievements', 'awards', 'accomplishments'),
}
ROLE_PROFILES = {
    'software engineer': {
        'aliases': (
            'software engineer', 'software developer', 'application developer',
            'programmer', 'developer engineer'
        ),
        'keywords': (
            'python', 'java', 'javascript', 'sql', 'git', 'api',
            'docker', 'aws', 'flask', 'django', 'react', 'node.js'
        ),
    },
    'backend developer': {
        'aliases': ('backend developer', 'back end developer', 'server-side developer'),
        'keywords': (
            'python', 'java', 'sql', 'api', 'flask', 'django',
            'fastapi', 'postgresql', 'mysql', 'docker', 'aws', 'git'
        ),
    },
    'frontend developer': {
        'aliases': ('frontend developer', 'front end developer', 'ui developer'),
        'keywords': (
            'javascript', 'react', 'html', 'css', 'typescript',
            'ui', 'responsive', 'git', 'api', 'redux'
        ),
    },
    'full stack developer': {
        'aliases': ('full stack developer', 'fullstack developer'),
        'keywords': (
            'javascript', 'react', 'node.js', 'python', 'sql',
            'api', 'html', 'css', 'docker', 'git', 'mongodb'
        ),
    },
    'data analyst': {
        'aliases': ('data analyst', 'business analyst'),
        'keywords': (
            'sql', 'excel', 'power bi', 'tableau', 'python',
            'pandas', 'numpy', 'data analysis', 'dashboard', 'reporting'
        ),
    },
    'data scientist': {
        'aliases': ('data scientist', 'machine learning engineer'),
        'keywords': (
            'python', 'machine learning', 'tensorflow', 'pytorch',
            'pandas', 'numpy', 'scikit-learn', 'sql', 'data analysis'
        ),
    },
    'devops engineer': {
        'aliases': ('devops engineer', 'site reliability engineer', 'platform engineer'),
        'keywords': (
            'docker', 'kubernetes', 'aws', 'azure', 'linux',
            'ci/cd', 'jenkins', 'terraform', 'git', 'python'
        ),
    },
}
ROLE_TOKEN_STOPWORDS = {'and', 'with', 'for', 'the', 'a', 'an'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def clean_text(text):
    return re.sub(r'\s+', ' ', html.unescape(text)).strip()


def extract_text_from_txt(file_path):
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as file:
        return clean_text(file.read())


def extract_text_from_pdf(file_path):
    if PdfReader is None:
        return ''

    reader = PdfReader(file_path)
    page_text = [page.extract_text() or '' for page in reader.pages]
    return clean_text(' '.join(page_text))


def extract_text_from_docx(file_path):
    with zipfile.ZipFile(file_path) as archive:
        xml_content = archive.read('word/document.xml').decode('utf-8', errors='ignore')
    text = re.sub(r'<[^>]+>', ' ', xml_content)
    return clean_text(text)


def extract_text_from_binary(file_path):
    with open(file_path, 'rb') as file:
        raw_content = file.read().decode('latin-1', errors='ignore')
    chunks = re.findall(r'[A-Za-z0-9@#%&+:/().,\-\s]{4,}', raw_content)
    return clean_text(' '.join(chunks))


def extract_resume_text(file_path, extension):
    try:
        if extension == 'pdf':
            extracted_text = extract_text_from_pdf(file_path)
            return extracted_text or extract_text_from_binary(file_path)
        if extension == 'txt':
            return extract_text_from_txt(file_path)
        if extension == 'docx':
            return extract_text_from_docx(file_path)
        return extract_text_from_binary(file_path)
    except Exception:
        return ''


def detect_skills(resume_text):
    text_lower = resume_text.lower()
    detected = {}
    for skill, pattern in SKILL_PATTERNS.items():
        matches = re.findall(pattern, text_lower)
        if matches:
            detected[skill] = 'Strong match' if len(matches) >= 2 else 'Detected'
    return detected


def extract_experience_years(resume_text):
    matches = re.findall(r'(\d{1,2})\+?\s+years?', resume_text.lower())
    if not matches:
        return 0
    return max(int(years) for years in matches)


def keyword_present(keyword, resume_text_lower):
    escaped = re.escape(keyword.lower()).replace(r'\ ', r'\s+')
    pattern = rf'(?<!\w){escaped}(?!\w)'
    return bool(re.search(pattern, resume_text_lower))


def detect_sections(resume_text):
    text_lower = resume_text.lower()
    sections = {}
    for section_name, markers in SECTION_PATTERNS.items():
        sections[section_name] = any(marker in text_lower for marker in markers)
    return sections


def detect_contact_details(resume_text):
    text_lower = resume_text.lower()
    return {
        'email': bool(re.search(r'[\w\.-]+@[\w\.-]+\.\w+', resume_text)),
        'phone': bool(re.search(r'(\+?\d[\d\s().-]{8,}\d)', resume_text)),
        'linkedin': 'linkedin.com' in text_lower or 'linkedin' in text_lower,
        'github': 'github.com' in text_lower or 'github' in text_lower,
    }


def count_quantified_results(resume_text):
    patterns = (
        r'\b\d+(?:\.\d+)?%\b',
        r'\b\d+\+?\s+(?:years?|months?|projects?|clients?|users?|features?|teams?)\b',
        r'\b(?:increased|reduced|improved|optimized|delivered|saved|boosted)\b[^.]{0,30}\b\d+',
    )
    count = 0
    for pattern in patterns:
        count += len(re.findall(pattern, resume_text.lower()))
    return count


def get_role_profile(job_title):
    normalized_job_title = (job_title or '').strip().lower()
    if not normalized_job_title:
        return None

    for role_name, profile in ROLE_PROFILES.items():
        if role_name in normalized_job_title:
            return profile
        if any(alias in normalized_job_title for alias in profile['aliases']):
            return profile
    return None


def get_role_keywords(job_title):
    role_profile = get_role_profile(job_title)
    if role_profile is not None:
        return role_profile

    title_tokens = [
        token
        for token in re.findall(r'[a-zA-Z]{3,}', (job_title or '').lower())
        if token not in ROLE_TOKEN_STOPWORDS
    ]
    if not title_tokens:
        return {'aliases': (), 'keywords': ()}

    return {
        'aliases': tuple(title_tokens),
        'keywords': tuple(title_tokens),
    }


def evaluate_keyword_coverage(resume_text, job_title):
    resume_text_lower = resume_text.lower()
    role_profile = get_role_keywords(job_title)
    keywords = list(dict.fromkeys(role_profile.get('keywords', ())))

    if not keywords:
        return {
            'present_keywords': [],
            'missing_keywords': [],
            'keyword_coverage': None,
            'role_profile': role_profile,
        }

    present_keywords = [keyword for keyword in keywords if keyword_present(keyword, resume_text_lower)]
    missing_keywords = [keyword for keyword in keywords if keyword not in present_keywords]
    keyword_coverage = round((len(present_keywords) / len(keywords)) * 100)

    return {
        'present_keywords': present_keywords,
        'missing_keywords': missing_keywords,
        'keyword_coverage': keyword_coverage,
        'role_profile': role_profile,
    }


def calculate_job_title_match(resume_text, job_title, role_profile, present_keywords):
    if not job_title:
        return None

    resume_text_lower = resume_text.lower()
    title_tokens = [
        token
        for token in re.findall(r'[a-zA-Z]{3,}', job_title.lower())
        if token not in ROLE_TOKEN_STOPWORDS
    ]
    alias_matches = sum(1 for alias in role_profile.get('aliases', ()) if keyword_present(alias, resume_text_lower))
    token_matches = sum(1 for token in title_tokens if keyword_present(token, resume_text_lower))
    keyword_total = max(len(role_profile.get('keywords', ())), 1)
    keyword_score = (len(present_keywords) / keyword_total) * 35
    alias_score = min(alias_matches, 2) * 20
    token_score = ((token_matches / max(len(title_tokens), 1)) * 25) if title_tokens else 0

    return round(min(100, alias_score + token_score + keyword_score))


def get_extraction_quality(word_count, extension):
    if word_count >= 180:
        return 'Strong'
    if word_count >= 70:
        return 'Fair'
    if extension == 'pdf':
        return 'Weak'
    return 'Low'


def build_strengths(
    detected_skills,
    contact_details,
    sections_found,
    experience_years,
    job_title_match,
    quantified_results,
    keyword_coverage,
):
    strengths = []

    if len(detected_skills) >= 4:
        strengths.append(f"Good skill coverage detected: {', '.join(list(detected_skills.keys())[:6])}.")
    if contact_details['email'] and contact_details['phone']:
        strengths.append('Core contact details are present.')
    if experience_years:
        strengths.append(f'Experience mentions suggest about {experience_years}+ years in the field.')
    if sum(sections_found.values()) >= 4:
        strengths.append('Resume structure looks organized with several standard ATS-friendly sections.')
    if quantified_results >= 2:
        strengths.append('Resume includes measurable achievements, which improves impact.')
    if job_title_match is not None and job_title_match >= 60:
        strengths.append('Role alignment is solid for the requested target role.')
    elif keyword_coverage is not None and keyword_coverage >= 50:
        strengths.append('Several role-relevant keywords were found in the resume.')

    if not strengths:
        strengths.append('The resume upload completed and the file could be analyzed successfully.')

    return strengths


def build_suggestions(
    job_title,
    missing_keywords,
    contact_details,
    sections_found,
    experience_years,
    quantified_results,
    word_count,
    extraction_quality,
    extension,
):
    suggestions = []

    if extraction_quality == 'Weak' and extension == 'pdf':
        suggestions.append('Try a text-based PDF or DOCX file. Scanned PDFs often hide text from automatic analysis.')
    if missing_keywords:
        suggestions.append(
            f"Add role-relevant keywords where truthful: {', '.join(missing_keywords[:6])}."
        )
    if not contact_details['email'] or not contact_details['phone']:
        suggestions.append('Place both email and phone number clearly in the header section.')
    if not sections_found['Skills']:
        suggestions.append('Add a dedicated Skills section so ATS systems can read your core tools faster.')
    if not sections_found['Projects']:
        suggestions.append('Include a Projects section with 2-3 relevant projects and your exact contributions.')
    if not sections_found['Experience']:
        suggestions.append('Add a clear Experience section with role names, companies, and dates.')
    if quantified_results < 2:
        suggestions.append('Add measurable outcomes such as percentages, counts, or time saved to strengthen impact.')
    if experience_years == 0:
        suggestions.append('Mention experience duration explicitly, for example "2 years" or "3+ years".')
    if word_count < 120:
        suggestions.append('The resume looks short. Add more relevant detail about responsibilities, tools, and results.')
    if job_title and not sections_found['Summary']:
        suggestions.append(f'Add a short professional summary tailored for the {job_title} role.')

    if not suggestions:
        suggestions.append('Keep tailoring this resume for each role by reordering the most relevant skills and achievements near the top.')

    return suggestions


def build_feedback_points(
    score,
    detected_skills,
    job_title,
    job_title_match,
    experience_years,
    education_found,
    keyword_coverage,
    extraction_quality,
):
    feedback_points = []

    if detected_skills:
        feedback_points.append(f"Detected skills: {', '.join(list(detected_skills.keys())[:8])}.")
    else:
        feedback_points.append('No common technical skills were confidently detected in the resume text.')

    if job_title:
        if job_title_match is not None and job_title_match >= 75:
            feedback_points.append(f'The resume aligns strongly with the requested role: {job_title}.')
        elif job_title_match is not None and job_title_match >= 45:
            feedback_points.append(f'The resume shows moderate alignment with the requested role: {job_title}.')
        else:
            feedback_points.append(f'The resume needs more role-specific alignment for {job_title}.')

    if keyword_coverage is not None:
        feedback_points.append(f'Keyword coverage for the target role is {keyword_coverage}%.')

    if experience_years:
        feedback_points.append(f'Estimated experience detected: about {experience_years}+ years.')
    else:
        feedback_points.append('Work experience duration was not clearly detected.')

    feedback_points.append(
        'Education details were identified.' if education_found else 'Education details were not easy to detect.'
    )

    if extraction_quality in {'Weak', 'Low'}:
        feedback_points.append('Text extraction quality was limited, which may reduce analysis accuracy.')

    if score >= 80:
        feedback_points.append('Overall, this resume appears strong for screening.')
    elif score >= 60:
        feedback_points.append('Overall, this resume is promising but still has room to improve ATS alignment.')
    else:
        feedback_points.append('Overall, this resume needs stronger content and clearer role targeting.')

    return feedback_points


def build_contact_summary(contact_details):
    available = [label for label, present in contact_details.items() if present]
    if len(available) == 4:
        return 'Email, phone, LinkedIn, and GitHub found'
    if len(available) >= 2:
        return f"Found: {', '.join(available[:4]).title()}"
    if len(available) == 1:
        return f"Only {available[0].title()} found"
    return 'Contact details need improvement'


def analyze_resume(file_path, original_filename, job_title=''):
    extension = original_filename.rsplit('.', 1)[1].lower()
    resume_text = extract_resume_text(file_path, extension)
    word_count = len(re.findall(r'\b\w+\b', resume_text))
    extraction_quality = get_extraction_quality(word_count, extension)
    detected_skills = detect_skills(resume_text)
    contact_details = detect_contact_details(resume_text)
    education_found = any(keyword in resume_text.lower() for keyword in EDUCATION_KEYWORDS)
    sections_found = detect_sections(resume_text)
    experience_years = extract_experience_years(resume_text)
    quantified_results = count_quantified_results(resume_text)
    keyword_analysis = evaluate_keyword_coverage(resume_text, job_title)
    present_keywords = keyword_analysis['present_keywords']
    missing_keywords = keyword_analysis['missing_keywords']
    keyword_coverage = keyword_analysis['keyword_coverage']
    role_profile = keyword_analysis['role_profile']
    job_title_match = calculate_job_title_match(resume_text, job_title, role_profile, present_keywords)

    section_count = sum(sections_found.values())
    section_total = len(sections_found)
    completeness_score = round((section_count / section_total) * 100)
    contact_score = round((sum(contact_details.values()) / len(contact_details)) * 100)
    keyword_score = keyword_coverage if keyword_coverage is not None else min(len(detected_skills) * 12, 100)
    ats_score = round((keyword_score * 0.45) + (completeness_score * 0.35) + (contact_score * 0.20))

    score = 15
    score += min(len(detected_skills) * 5, 30)
    score += round((keyword_coverage or 0) * 0.25)
    score += round(completeness_score * 0.15)
    score += 8 if contact_details['email'] else 0
    score += 8 if contact_details['phone'] else 0
    score += 4 if contact_details['linkedin'] else 0
    score += 4 if contact_details['github'] else 0
    score += min(experience_years * 2, 10)
    score += min(quantified_results * 2, 8)
    score += 8 if education_found else 0
    score += 6 if word_count >= 180 else 3 if word_count >= 100 else 0
    if extraction_quality == 'Weak':
        score -= 10
    elif extraction_quality == 'Low':
        score -= 5
    score = max(0, min(100, round(score)))

    feedback_points = build_feedback_points(
        score=score,
        detected_skills=detected_skills,
        job_title=job_title,
        job_title_match=job_title_match,
        experience_years=experience_years,
        education_found=education_found,
        keyword_coverage=keyword_coverage,
        extraction_quality=extraction_quality,
    )
    strengths = build_strengths(
        detected_skills=detected_skills,
        contact_details=contact_details,
        sections_found=sections_found,
        experience_years=experience_years,
        job_title_match=job_title_match,
        quantified_results=quantified_results,
        keyword_coverage=keyword_coverage,
    )
    suggestions = build_suggestions(
        job_title=job_title,
        missing_keywords=missing_keywords,
        contact_details=contact_details,
        sections_found=sections_found,
        experience_years=experience_years,
        quantified_results=quantified_results,
        word_count=word_count,
        extraction_quality=extraction_quality,
        extension=extension,
    )
    found_sections = [name for name, present in sections_found.items() if present]
    missing_sections = [name for name, present in sections_found.items() if not present]

    summary = (
        f"Resume scored {score}/100 with ATS readiness {ats_score}/100, "
        f"{len(detected_skills)} detected skills, and {completeness_score}% section coverage."
    )

    return {
        'score': score,
        'ats_score': ats_score,
        'skills': detected_skills,
        'feedback': ' '.join(feedback_points),
        'feedback_points': feedback_points,
        'strengths': strengths,
        'suggestions': suggestions,
        'summary': summary,
        'job_title_match': job_title_match,
        'requested_job_title': job_title or None,
        'experience_years': experience_years,
        'contact_summary': build_contact_summary(contact_details),
        'keyword_coverage': keyword_coverage,
        'present_keywords': present_keywords,
        'missing_keywords': missing_keywords[:8],
        'found_sections': found_sections,
        'missing_sections': missing_sections,
        'section_count': section_count,
        'section_total': section_total,
        'completeness_score': completeness_score,
        'quantified_results': quantified_results,
        'word_count': word_count,
        'extraction_quality': extraction_quality,
        'analyzed': True,
    }

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    resumes = db.relationship('Resume', backref='user', lazy=True, cascade='all, delete-orphan')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Resume(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    original_filename = db.Column(db.String(255), nullable=False)
    score = db.Column(db.Float, default=0.0)
    job_title = db.Column(db.String(255))
    skills = db.Column(db.JSON, default={})
    feedback = db.Column(db.Text)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)
    analyzed = db.Column(db.Boolean, default=False)

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        data = request.get_json() or {}
        user = User.query.filter_by(username=data.get('username')).first()
        if user and user.check_password(data.get('password')):
            login_user(user)
            return jsonify({'success': True}), 200
        return jsonify({'success': False, 'message': 'Invalid username or password.'}), 401
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        data = request.get_json() or {}
        username = (data.get('username') or '').strip()
        email = (data.get('email') or '').strip()
        password = data.get('password') or ''
        confirm_password = data.get('confirm_password') or ''

        if not username or not email or not password:
            return jsonify({'success': False, 'message': 'All fields are required.'}), 400

        if password != confirm_password:
            return jsonify({'success': False, 'message': 'Passwords do not match.'}), 400

        if User.query.filter_by(username=username).first():
            return jsonify({'success': False, 'message': 'Username already exists.'}), 409

        if User.query.filter_by(email=email).first():
            return jsonify({'success': False, 'message': 'Email already exists.'}), 409

        user = User(username=username, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        login_user(user)
        return jsonify({'success': True}), 201
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html')

@app.route('/api/upload', methods=['POST'])
@login_required
def upload_resume():
    uploaded_file = request.files.get('resume')
    job_title = (request.form.get('job_title') or '').strip()

    if uploaded_file is None:
        return jsonify({'success': False, 'message': 'Please select a resume file.'}), 400

    if not uploaded_file.filename:
        return jsonify({'success': False, 'message': 'Resume file name is missing.'}), 400

    if not allowed_file(uploaded_file.filename):
        return jsonify({
            'success': False,
            'message': 'Only PDF, DOC, DOCX, and TXT files are allowed.'
        }), 400

    original_filename = secure_filename(uploaded_file.filename)
    extension = original_filename.rsplit('.', 1)[1].lower()
    stored_filename = f"{uuid.uuid4().hex}.{extension}"
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], stored_filename)

    uploaded_file.save(file_path)
    analysis = analyze_resume(file_path, original_filename, job_title)

    resume = Resume(
        user_id=current_user.id,
        filename=stored_filename,
        original_filename=original_filename,
        job_title=job_title or None,
        analyzed=analysis['analyzed'],
        feedback=analysis['feedback'],
        skills=analysis['skills'],
        score=analysis['score'],
    )
    db.session.add(resume)
    db.session.commit()

    return jsonify({
        'success': True,
        'message': 'Resume uploaded successfully.',
        'resume': {
            'id': resume.id,
            'filename': resume.original_filename,
            'job_title': resume.job_title,
            'score': resume.score,
        }
        ,
        'analysis': analysis,
    }), 201

with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
