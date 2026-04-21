# ResumeRanker � AI-Based Resume Screening Tool

A professional web application for intelligent resume screening and analysis using artificial intelligence. ResumeRanker helps HR professionals and recruiters automatically evaluate and score resumes based on job requirements.

## ?? Table of Contents

- [Features](#features)
- [Project Structure](#project-structure)
- [Tech Stack](#tech-stack)
- [Installation](#installation)
- [Configuration](#configuration)
- [Running the Application](#running-the-application)
- [Usage Guide](#usage-guide)
- [API Endpoints](#api-endpoints)
- [Database Models](#database-models)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [License](#license)

## ? Features

### User Authentication
- Secure user registration and login system
- Password hashing with Werkzeug security
- Session management with Flask-Login
- Persistent user sessions

### Resume Management
- Upload resumes in multiple formats (PDF, DOC, DOCX, TXT)
- Store and organize resumes by job title
- View resume analysis history
- Delete resumes with permanent storage cleanup

### AI-Powered Analysis
- Automatic resume scoring (0-100)
- Skill detection and extraction
- Job title matching
- Detailed feedback and recommendations
- Score-based resume ranking

### Professional Dashboard
- Interactive dashboard with real-time statistics
- Resume analytics overview
- Recent resumes listing
- Detailed resume viewer with modals
- Responsive design for all devices

### Resume Analytics
- Total resumes count
- Analyzed resumes tracking
- Average score calculation
- Skill breakdown and analysis
- Performance metrics

## ?? Project Structure

\\\
ResumeRanker/
+-- backend/
�   +-- app.py                    # Flask application main file
�   +-- requirements.txt           # Python dependencies
�   +-- uploads/                  # Uploaded resume storage
�   +-- resumeranker.db          # SQLite database
�   +-- config.py                 # Configuration settings
�
+-- frontend/
�   +-- templates/
�   �   +-- login.html            # Login page
�   �   +-- register.html         # Registration page
�   �   +-- dashboard.html        # Main dashboard
�   �   +-- 404.html             # Error page
�   �   +-- 500.html             # Server error page
�   �
�   +-- static/
�       +-- css/
�       �   +-- styles.css        # Professional styling
�       �
�       +-- js/
�           +-- script.js         # Client-side functionality
�
+-- README.md                     # This file
+-- .gitignore                    # Git ignore rules
+-- .env                          # Environment variables (optional)
\\\

## ??? Tech Stack

### Backend
- **Python 3.8+** - Programming language
- **Flask 3.0.0** - Web framework
- **SQLAlchemy 3.1.1** - ORM database management
- **Flask-SQLAlchemy** - SQLAlchemy integration
- **Flask-Login 0.6.3** - User session management
- **Werkzeug 3.0.1** - Security utilities (password hashing)

### Frontend
- **HTML5** - Markup structure
- **CSS3** - Responsive styling with flexbox & grid
- **JavaScript (ES6+)** - Interactive functionality
- **Fetch API** - Asynchronous HTTP requests

### Database
- **SQLite** - Lightweight relational database
- **JSON** - Structured data storage for skills

### Deployment Ready
- Compatible with Gunicorn, uWSGI
- Environment variable support
- CORS ready

## ?? Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- Virtual environment (recommended)

### Step 1: Clone/Download Repository
\\\ash
cd ResumeRanker
\\\

### Step 2: Create Virtual Environment (Recommended)
\\\ash
# On Windows
python -m venv venv
venv\\Scripts\\activate

# On macOS/Linux
python3 -m venv venv
source venv/bin/activate
\\\

### Step 3: Install Dependencies
\\\ash
cd backend
pip install -r requirements.txt
\\\

### Step 4: Initialize Database
\\\ash
# Database will be created automatically on first run
# Or manually run:
python -c "from app import app, db; app.app_context().push(); db.create_all()"
\\\

## ?? Configuration

### make secret key
python -c "import secrets; print(secrets.token_hex(32))"

### Environment Variables
Create a \.env\ file in the backend directory:

\\\env
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///resumeranker.db
MAX_CONTENT_LENGTH=16777216
\\\



## ?? Running the Application

### Development Mode
\\\ash
cd backend
python app.py
\\\

The application will start at \http://localhost:5000\

### Production Mode with Gunicorn
\\\ash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
\\\

### Production Mode with uWSGI
\\\ash
pip install uwsgi
uwsgi --http :5000 --wsgi-file app.py --callable app --processes 4 --threads 2
\\\

## ?? Usage Guide

### 1. User Registration
1. Navigate to the application homepage
2. Click "Register here" link on login page
3. Fill in username, email, password
4. Click "Register" button
5. You'll be automatically logged in and redirected to dashboard

### 2. User Login
1. Enter your username and password
2. Click "Login" button
3. Access your personalized dashboard

### 3. Upload Resume
1. Click "Upload Resume" in sidebar
2. Select job title (optional)
3. Drag and drop file or click to browse
4. Supported formats: PDF, DOC, DOCX, TXT
5. Click "Upload & Analyze"
6. View results on dashboard

### 4. View Resume Details
1. Click "View" button on any resume in dashboard
2. Modal opens with:
   - Resume score percentage
   - Job title match
   - Detected skills with proficiency
   - AI feedback and recommendations

### 5. Manage Resumes
1. Go to "My Resumes" section
2. View all uploaded resumes
3. Click "View Details" for analysis
4. Click "Delete" to remove resume

### 6. View Dashboard Analytics
1. Dashboard Overview shows:
   - Total resumes uploaded
   - Successfully analyzed resumes count
   - Average resume score
   - Recent resumes table

## ?? API Endpoints

### Authentication
- **POST** \/login\ - User login
- **POST** \/register\ - User registration
- **GET** \/logout\ - User logout (requires authentication)

### Resume Operations
- **POST** \/api/upload\ - Upload and analyze resume
- **GET** \/api/resumes\ - Get all user resumes
- **GET** \/api/resume/<id>\ - Get specific resume details
- **DELETE** \/api/resume/<id>\ - Delete a resume

### Views
- **GET** \/\ - Home/redirect to dashboard or login
- **GET** \/dashboard\ - Main dashboard (requires authentication)
- **GET** \/login\ - Login page
- **GET** \/register\ - Registration page

## ?? Database Models

### User Model
\\\
User
+-- id (Integer, Primary Key)
+-- username (String, Unique)
+-- email (String, Unique)
+-- password_hash (String)
+-- created_at (DateTime)
+-- resumes (Relationship)
\\\

### Resume Model
\\\
Resume
+-- id (Integer, Primary Key)
+-- user_id (Integer, Foreign Key)
+-- filename (String)
+-- original_filename (String)
+-- score (Float)
+-- job_title (String)
+-- skills (JSON)
+-- feedback (Text)
+-- uploaded_at (DateTime)
+-- analyzed (Boolean)
+-- user (Relationship)
\\\

## ?? Troubleshooting

### Issue: "Module not found" error
**Solution:** Ensure all dependencies are installed:
\\\ash
pip install -r requirements.txt
\\\

### Issue: Database locked error
**Solution:** Delete \
esumeranker.db\ and restart the application

### Issue: Port 5000 already in use
**Solution:** Change port in app.py:
\\\python
app.run(debug=True, host='0.0.0.0', port=5001)
\\\

### Issue: File upload fails
**Solution:** Check \uploads\ folder permissions and ensure directory exists

### Issue: Login redirect loop
**Solution:** Clear browser cookies and try again

## ?? File Upload Guidelines

- **Maximum file size:** 16MB
- **Supported formats:** PDF, DOC, DOCX, TXT
- **Recommended format:** PDF (best formatting preservation)
- **File naming:** Keep names simple without special characters

## ?? Security Considerations

1. **Change SECRET_KEY** in production
2. **Use HTTPS** for production deployment
3. **Set strong passwords** for all user accounts
4. **Regularly backup** database files
5. **Validate file uploads** server-side (already implemented)
6. **Set appropriate file permissions** for uploads folder
7. **Keep dependencies updated** for security patches

## ?? Future Enhancements

- AI-powered resume scoring using machine learning
- Multi-language support
- Resume comparison feature
- Batch resume upload processing
- Email notifications
- Resume template suggestions
- Advanced filtering and search
- Export analytics reports
- Integration with ATS systems
- Resume improvement recommendations

## ?? Tips & Best Practices

1. **Regular Backups:** Backup \
esumeranker.db\ regularly
2. **Log Monitoring:** Enable Flask logging in production
3. **Performance:** Use reverse proxy (Nginx/Apache) for production
4. **Scalability:** Consider PostgreSQL for larger deployments
5. **Security:** Implement rate limiting for API endpoints

## ?? Support

For issues and feature requests, please:
1. Check troubleshooting section
2. Review error messages carefully
3. Check application logs
4. Ensure all dependencies are installed

## ?? License

This project is provided as-is for educational and professional use.

## ?? Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## ?? Project Statistics

- **Backend Routes:** 9 endpoints
- **Frontend Pages:** 3 main pages
- **Database Models:** 2 entities
- **JavaScript Functions:** 10+ utility functions
- **CSS Classes:** 50+ styling classes

## ?? Version Info

- **Version:** 1.0.0
- **Release Date:** 2024
- **Last Updated:** April 2024
- **Status:** Production Ready

---

**ResumeRanker** - Making resume screening smarter, faster, and easier! ??
