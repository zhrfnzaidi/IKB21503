# Secure Inventory Management System

A Django-based secure web application developed for **IKB21503 – Secure Software Development**.
This project implements OWASP Top 10 / ASVS-aligned security controls on top of a fully functional
Inventory Management CRUD module with Role-Based Access Control (RBAC).

---

## 1. Project Description

This system allows users to register, log in, and manage inventory items through a
Create/Read/Update/Delete (CRUD) interface. It demonstrates secure coding practices including
input validation, authentication & session security, access control, error handling, sensitive
data protection, and output encoding, following OWASP guidelines.

**Key Features:**
- User registration and login authentication
- Role-Based Access Control (Admin / Normal User)
- Inventory CRUD module
- User profile page
- Audit log page (login attempts & key activities)
- Custom error pages (400 / 403 / 404 / 500)

---

## 2. Security Features Summary

| Security Control | Status | Notes |
|---|---|---|
| Input Validation | ✅ Implemented | Server-side validation, ORM-based queries |
| Authentication & Session Management | ✅ Implemented | Strong password policy, session timeout, CSRF protection, secure cookies |
| Access Control (RBAC) | ✅ Implemented | Admin vs Normal User permissions enforced |
| Error Handling | ✅ Implemented | Custom 403/404/500 pages, no stack traces exposed |
| Sensitive Data Protection | ✅ Implemented | Passwords hashed, secrets via `.env` |
| File Upload Security | ✅ Implemented | MIME validation, size limits, UUID renaming |
| Configuration Security | ✅ Implemented | `.env` for secrets, `DEBUG` controlled via environment |
| Logging & Monitoring | ✅ Implemented | Logging of failed logins & admin actions |
| Dependency Management | ✅ Implemented | Dependency scanning (OWASP Dependency-Check / Snyk) |
| Output Encoding | ✅ Implemented | Django template auto-escaping (XSS prevention) |

---

## 3. Installation & Setup

### Prerequisites
- Python 3.13+
- pip
- Git

### Steps

1. **Clone the repository**
   ```bash
   git clone https://github.com/zhrfnzaidi/IKB21503.git
   cd IKB21503
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**

   Copy `.env.example` to `.env` and fill in your own values:
   ```bash
   cp .env.example .env
   ```
   Then generate a secret key:
   ```bash
   python manage.py shell
   ```
   ```python
   from django.core.management.utils import get_random_secret_key
   print(get_random_secret_key())
   exit()
   ```
   Paste the generated key into `.env` as `SECRET_KEY=...`

5. **Apply database migrations**
   ```bash
   python manage.py migrate
   ```

6. **Create a superuser (Admin account)**
   ```bash
   python manage.py createsuperuser
   ```

7. **Run the development server**
   ```bash
   python manage.py runserver
   ```

8. Open your browser at `http://127.0.0.1:8000/`

---

## 4. Dependencies

See [`requirements.txt`](./requirements.txt) for the full list of Python dependencies and pinned versions.

---

## 5. Project Structure

```
/accounts        - Main app (models, views, auth, RBAC, inventory CRUD)
/core            - Project settings, URLs, WSGI/ASGI config
/templates       - HTML templates (login, register, dashboard, error pages, etc.)
.env.example     - Sample environment variables (no real secrets)
.gitignore       - Files excluded from version control
requirements.txt - Python dependencies
manage.py        - Django management script
```

---

## 6. Team Members

| Name | Student ID | GitHub Username | Role/Contribution |
|---|---|---|---|
| zaim zharfan| 52215225268 | zhrfnzaidi | Member 3 |
| dinie zikri | 52215225364 | Diniezikri11 | Member 1 |
| mirza ilham | 52215225291 | Rinkishizika | Member 4 |
| abdul muhaimin | 52227225179 | muheikeladi | Member 2 |


## 7. Course Information

- **Course:** IKB21503 – Secure Software Development
- **Campus:** UniKL MIIT
- **Project:** Secure Microservice-Based Web Application with OWASP-Compliant Development Practices
