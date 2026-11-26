
# IncidentFlow – Incident Management API

IncidentFlow is a RESTful backend application built using FastAPI and PostgreSQL to manage incidents through structured APIs.

## Features

- User registration and login
- JWT-based authentication
- Password hashing for secure password storage
- Role-Based Access Control (RBAC)
- Admin and Engineer roles
- Create, retrieve, update, and delete incidents
- Incident status and lifecycle validation
- PostgreSQL database integration
- SQLAlchemy ORM
- Database migrations using Alembic
- API testing using Pytest

## Technology Stack

- **Language:** Python
- **Backend Framework:** FastAPI
- **Database:** PostgreSQL
- **ORM:** SQLAlchemy
- **Authentication:** JWT
- **Data Validation:** Pydantic
- **Database Migrations:** Alembic
- **Testing:** Pytest
- **Version Control:** Git and GitHub

## Project Structure

```text
Fast_api/
│
├── alembic/
├── tests/
├── auth.py
├── database.py
├── main.py
├── models.py
├── schemas.py
├── security.py
├── alembic.ini
├── requirements.txt
└── .gitignore
```

## Installation and Setup

1. Clone the repository:

```bash
git clone https://github.com/Avinashmanugonda/IncidentFlow.git
```

2. Navigate into the project directory:

```bash
cd IncidentFlow
```

3. Create a virtual environment:

```bash
python -m venv fast
```

4. Activate the virtual environment:

Windows:

```bash
fast\Scripts\activate
```

5. Install dependencies:

```bash
pip install -r requirements.txt
```

6. Configure your database connection and required environment variables.

7. Run the application:

```bash
uvicorn main:app --reload
```

## API Documentation

After starting the application, access the interactive API documentation at:

```text
http://127.0.0.1:8000/docs
```

## Running Tests

Run the test suite using:

```bash
pytest
```

## Database Migrations

Apply database migrations using:

```bash
alembic upgrade head
```

## Purpose

This project demonstrates practical backend development concepts, including REST API development, authentication, authorization, database management, migrations, and automated testing.
