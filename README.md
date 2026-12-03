# Expense Tracker & Budget Manager

A modern Django-powered personal finance management application that helps users track daily income and expenses, manage monthly budgets, analyze spending patterns, and monitor their financial activities through interactive dashboards.

## Overview

Expense Tracker & Budget Manager is designed to simplify personal financial management through an organized and user-friendly web application.

The application provides transaction management, customizable categories, monthly budget tracking, spending analytics, budget alerts, and downloadable financial reports.

## Features

- Income and expense management
- Custom transaction categories
- Monthly budget planning
- Interactive financial dashboard
- Income, expense and balance summaries
- Category-wise spending analytics
- Monthly financial trends
- Budget utilization monitoring
- Budget alerts and notifications
- Transaction history and filtering
- Date-based search
- Downloadable financial reports
- Responsive user interface

## Technology Stack

| Technology  | Purpose                   |
| ----------- | ------------------------- |
| Python      | Programming language      |
| Django      | Backend framework         |
| SQLite      | Database                  |
| HTML5       | Page structure            |
| CSS3        | Styling                   |
| Bootstrap 5 | Responsive UI             |
| JavaScript  | Interactive functionality |
| Chart.js    | Data visualization        |
| Django ORM  | Database operations       |

## Project Architecture

The project follows Django's Model-View-Template (MVT) architecture.

## Project Structure

```text
Expense-Tracker-Budget-Manager/
│
├── config/
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── core/
│   ├── migrations/
│   │   ├── __init__.py
│   │   └── 0001_initial.py
│   │
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── tests.py
│   └── views.py
│
├── templates/
├── static/
├── media/
├── venv/
│
├── db.sqlite3
├── manage.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/charanepuri/expense-tracker-budget-manager-django.git
cd expense-tracker-budget-manager-django
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment

Windows:

```powershell
venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Run migrations

```bash
python manage.py migrate
```

### 6. Start the development server

```bash
python manage.py runserver
```

Open your browser:

```text
http://127.0.0.1:8000/
```

## Development Status

- [x] Phase 1 – Project Setup
- [ ] Phase 2 – Database Design
- [ ] Phase 3 – Frontend Foundation
- [ ] Phase 4 – Dashboard Development
- [ ] Phase 5 – Transaction Management
- [ ] Phase 6 – Category Management
- [ ] Phase 7 – Budget Management
- [ ] Phase 8 – Transaction History
- [ ] Phase 9 – Financial Reports
- [ ] Phase 10 – Testing & Deployment

## Learning Outcomes

- Django MVT architecture
- Django ORM and database relationships
- CRUD application development
- Form validation
- Financial calculations and business logic
- Data visualization using Chart.js
- Responsive frontend development
- Git and GitHub version control
- Django application deployment

## Author

**Charan Teja Epuri**

Aspiring Full Stack Developer

GitHub: https://github.com/charanepuri

LinkedIn: https://www.linkedin.com/in/charan-teja-972aa9231

---

_Developed as a Django portfolio project to demonstrate practical full-stack web development skills._
