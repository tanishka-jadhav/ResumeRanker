# ResumeRanker – AI-Based Resume Screening Tool

An intelligent web application that automates resume screening and analysis using Artificial Intelligence.  
**ResumeRanker** helps recruiters and HR professionals efficiently evaluate resumes, extract skills, and rank candidates based on job requirements.

---

# 🚀 Features

## 🔐 User Authentication
- Secure user registration and login
- Password hashing using Werkzeug
- Session management with Flask-Login
- Persistent login sessions

## 📄 Resume Management
- Upload resumes in:
  - PDF
  - DOC
  - DOCX
  - TXT
- Organize resumes by job role
- View resume history
- Delete uploaded resumes

## 🤖 AI-Powered Resume Analysis
- Resume scoring system (0–100)
- Skill extraction and detection
- Job-role matching
- AI-generated feedback
- Resume ranking based on score

## 📊 Interactive Dashboard
- Real-time analytics
- Total uploaded resumes
- Average candidate score
- Recent resume activity
- Responsive modern UI

## 📈 Resume Analytics
- Skill analysis
- Resume performance metrics
- Analysis tracking
- Candidate comparison support

---

# 🛠️ Tech Stack

## Backend
- Python 3.8+
- Flask
- Flask-SQLAlchemy
- Flask-Login
- SQLAlchemy
- Werkzeug

## Frontend
- HTML5
- CSS3
- JavaScript (ES6)

## Database
- SQLite

## Deployment
- Gunicorn
- uWSGI

---

# 📁 Project Structure

```bash
ResumeRanker/
│
├── backend/
│   ├── app.py
│   ├── config.py
│   ├── requirements.txt
│   ├── resumeranker.db
│   └── uploads/
│
├── frontend/
│   ├── templates/
│   │   ├── login.html
│   │   ├── register.html
│   │   ├── dashboard.html
│   │   ├── 404.html
│   │   └── 500.html
│   │
│   └── static/
│       ├── css/
│       │   └── styles.css
│       │
│       └── js/
│           └── script.js
│
├── .env
├── .gitignore
└── README.md
```

---

# ⚙️ Installation

## 1️⃣ Clone Repository

```bash
git clone https://github.com/your-username/ResumeRanker.git
cd ResumeRanker
```

---

## 2️⃣ Create Virtual Environment

### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

### macOS/Linux

```bash
python3 -m venv venv
source venv/bin/activate
```

---

## 3️⃣ Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

---

# 🔑 Environment Configuration

Create a `.env` file inside the `backend` folder.

```env
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=your-secret-key
DATABASE_URL=sqlite:///resumeranker.db
MAX_CONTENT_LENGTH=16777216
```

Generate secret key:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

---

# 🗄️ Initialize Database

```bash
python -c "from app import app, db; app.app_context().push(); db.create_all()"
```

---

# ▶️ Run Application

## Development Mode

```bash
python app.py
```

Application runs at:

```bash
http://localhost:5000
```

---

## Production Mode (Gunicorn)

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

---

# 📌 Usage Guide

## 👤 Register User
1. Open application
2. Click **Register**
3. Enter username, email, password
4. Login to dashboard

---

## 🔓 Login
1. Enter credentials
2. Access dashboard

---

## 📤 Upload Resume
1. Click **Upload Resume**
2. Select file
3. Add optional job title
4. Click **Upload & Analyze**

Supported formats:
- PDF
- DOC
- DOCX
- TXT

---

## 📋 View Resume Analysis
Each uploaded resume displays:
- Resume score
- Skills detected
- Job title match
- AI feedback
- Recommendations

---

## 🧹 Manage Resumes
- View uploaded resumes
- Delete resumes
- Track analysis history

---

# 🌐 API Endpoints

## Authentication

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/login` | User login |
| POST | `/register` | User registration |
| GET | `/logout` | User logout |

---

## Resume APIs

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/upload` | Upload & analyze resume |
| GET | `/api/resumes` | Get all resumes |
| GET | `/api/resume/<id>` | Get specific resume |
| DELETE | `/api/resume/<id>` | Delete resume |

---

# 🗃️ Database Models

## User Model

```python
User
├── id
├── username
├── email
├── password_hash
├── created_at
└── resumes
```

---

## Resume Model

```python
Resume
├── id
├── user_id
├── filename
├── original_filename
├── score
├── job_title
├── skills
├── feedback
├── uploaded_at
└── analyzed
```

---

# 🔒 Security Features

- Password hashing
- Secure session handling
- File validation
- Upload restrictions
- Authentication protection

---

# 📦 File Upload Guidelines

| Feature | Limit |
|---------|-------|
| Max File Size | 16MB |
| Formats | PDF, DOC, DOCX, TXT |
| Recommended | PDF |

---

# 🧠 Future Enhancements

- Machine Learning based scoring
- NLP resume parsing
- ATS compatibility checker
- Resume comparison
- Batch uploads
- Email notifications
- Advanced search & filters
- Multi-language support
- Cloud deployment support

---

# 🐞 Troubleshooting

## Module Not Found

```bash
pip install -r requirements.txt
```

---

## Database Locked

Delete:

```bash
resumeranker.db
```

Then restart application.

---

## Port Already in Use

Change port in `app.py`

```python
app.run(debug=True, port=5001)
```

---

# 🤝 Contributing

Contributions are welcome.

Steps:
1. Fork repository
2. Create feature branch
3. Commit changes
4. Push branch
5. Create Pull Request

---

# 📄 License

This project is provided for educational and professional purposes.

---

# 📊 Project Statistics

| Feature | Count |
|---------|-------|
| Backend Routes | 9 |
| Database Models | 2 |
| Frontend Pages | 5 |
| JS Functions | 10+ |
| CSS Components | 50+ |

---

# 👩‍💻 Author

**Tanishka Jadhav**  
B.Tech Computer Engineering Student

Interested in:
- AI & Machine Learning
- Data Science
- Web Development
- Cybersecurity

---

# ⭐ ResumeRanker

> Making Resume Screening Smarter, Faster, and AI-Powered 🚀
