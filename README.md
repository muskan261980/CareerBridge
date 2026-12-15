# CareerBridge – Campus Placement Intelligence Platform

CareerBridge is a web-based campus placement management platform designed to simplify and organize the placement process for students and administrators.

The platform allows students to maintain their academic profiles, explore job opportunities, check eligibility, apply for jobs and track application progress. Administrators can manage companies, job postings, applications and placement analytics.

## Features

### Student Module

- Student registration and login.
- Student profile management.
- Academic information and skills management.
- Browse available job opportunities.
- Check eligibility against job criteria.
- Apply for eligible jobs.
- Track application status.
- Receive application status notifications.

### Admin Module

- Role-based admin access.
- Manage company records.
- Create and manage job postings.
- Configure eligibility criteria.
- View and filter applications.
- Review applicants and update application statuses.
- Export application data to CSV.
- View placement analytics and reports.

### Eligibility Engine

The eligibility engine evaluates student profiles against job requirements, including:

- Eligible academic branches.
- Minimum CGPA.
- Class 10 and Class 12 percentages.
- Mandatory skills.
- Optional skills.

## Technology Stack

| Component            | Technology                             |
| -------------------- | -------------------------------------- |
| Backend              | Python, Django                         |
| Frontend             | Django Templates, HTML, CSS, Bootstrap |
| Database             | PostgreSQL                             |
| Charts and Analytics | Chart.js                               |
| Database Access      | Django ORM                             |
| Version Control      | Git and GitHub                         |

## Project Architecture

CareerBridge follows Django's Model–View–Template (MVT) architecture.

- **Models:** Manage application data and database relationships.
- **Views:** Handle business logic, authentication and application workflows.
- **Templates:** Render the user interface.
- **Database:** PostgreSQL stores application data.

## Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/muskan261980/CareerBridge.git
cd CareerBridge
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root and configure the database connection and Django settings required by the project.

Do not commit `.env` or expose passwords, secret keys or other credentials.

### 5. Apply database migrations

```bash
python manage.py migrate
```

### 6. Create an administrator account

```bash
python manage.py createsuperuser
```

### 7. Run the development server

```bash
python manage.py runserver
```

Open the local development address shown in your terminal, normally:

`http://127.0.0.1:8000/`

## Testing

Run the automated test suite:

```bash
python manage.py test
```

The project has passed **34 automated tests** in the development environment at the time of this README's preparation.

## Repository

GitHub: https://github.com/muskan261980/CareerBridge

## Future Improvements

- Enhanced student and administrator dashboards.
- Improved placement insights and reporting.
- Further UI/UX refinements.
- Production deployment and optimization.
