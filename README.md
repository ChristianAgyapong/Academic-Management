# Student Academic Management System (SAMS)

A comprehensive Django-based web application for managing student academics, courses, grades, attendance, and more.

## Features

### 🔐 Authentication & Security
- User authentication with role-based access control (Admin, Teacher, Student)
- **Google reCAPTCHA v2** integration for bot protection on:
  - Login form
  - Student/Teacher registration
  - Password reset
- Profile management with custom fields

### 📚 Course Management
- Create and manage courses and sections
- Course enrollment system
- Lesson and material upload
- Assignment management with file submissions
- Quiz creation with multiple-choice questions

### 📊 Grade Management
- Assignment grading system
- Final grade calculation
- Grade analytics and reporting
- Student performance tracking

### 📅 Attendance System
- Session-based attendance tracking
- Attendance summary and reports
- Late and absence management

### 🔔 Notifications
- Real-time notification system
- Assignment due date reminders
- Course announcements

### 📆 Calendar Integration
- Academic calendar events
- Course schedule visualization
- Important dates tracking

## Installation

### Prerequisites
- Python 3.8+
- pip
- Virtual environment (recommended)

### Setup Instructions

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd "Academic student"
   ```

2. **Create and activate virtual environment**
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # Linux/Mac
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure CAPTCHA (Important!)**
   - For development: Test keys are already configured
   - For production: See [CAPTCHA_SETUP.md](CAPTCHA_SETUP.md) for detailed instructions
   - Get production keys from: https://www.google.com/recaptcha/admin/create

5. **Run migrations**
   ```bash
   python manage.py migrate
   ```

6. **Create superuser**
   ```bash
   python manage.py createsuperuser
   ```

7. **Run the development server**
   ```bash
   python manage.py runserver
   ```

8. **Access the application**
   - Open browser to: http://127.0.0.1:8000/
   - Admin panel: http://127.0.0.1:8000/admin/

## CAPTCHA Setup

The application includes Google reCAPTCHA v2 for security. 

- **Development**: Test keys are pre-configured (always pass)
- **Production**: You MUST get real keys from Google

📖 **See [CAPTCHA_SETUP.md](CAPTCHA_SETUP.md) for complete setup instructions**

Quick setup for production:
1. Get keys from https://www.google.com/recaptcha/admin/create
2. Update `sams/settings.py`:
   ```python
   RECAPTCHA_PUBLIC_KEY = 'your-site-key'
   RECAPTCHA_PRIVATE_KEY = 'your-secret-key'
   ```

## Demo Credentials

See [DEMO_CREDENTIALS.md](DEMO_CREDENTIALS.md) for test user accounts.

## Project Structure

```
Academic student/
├── accounts/           # User authentication and profiles
├── courses/           # Course management
├── grades/            # Grading system
├── attendance/        # Attendance tracking
├── calendar_app/      # Calendar events
├── notifications/     # Notification system
├── templates/         # HTML templates
├── static/           # Static files (CSS, JS, images)
├── media/            # User uploaded files
└── sams/             # Project settings
```

## Technologies Used

- **Backend**: Django 4.2.7
- **Frontend**: Bootstrap 5, HTML5, CSS3, JavaScript
- **Forms**: django-crispy-forms with Bootstrap4
- **Security**: django-recaptcha (Google reCAPTCHA v2)
- **Database**: SQLite (development), PostgreSQL (production ready)

## Key Dependencies

```
Django==4.2.7
django-crispy-forms
crispy-bootstrap4
django-recaptcha
Pillow
```

## Security Features

✅ CSRF Protection (Django built-in)  
✅ SQL Injection Protection (Django ORM)  
✅ XSS Protection (Django templating)  
✅ Bot Protection (Google reCAPTCHA)  
✅ Password Hashing (Django authentication)  
✅ Session Management (Django sessions)

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## License

[Add your license here]

## Support

For CAPTCHA setup issues, see [CAPTCHA_SETUP.md](CAPTCHA_SETUP.md)  
For general issues, please open an issue on GitHub.

---

**Version**: 1.0  
**Last Updated**: January 2, 2026
