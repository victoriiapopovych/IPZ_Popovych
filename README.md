# StudentHub

StudentHub is a client-server academic management system for students, teachers, academic managers, and administrators.

The project combines a **Django REST Framework backend**, **MySQL database**, and a **PySide6 desktop client** with role-based interfaces and access control.

## Features

StudentHub provides separate workspaces for four user roles.

### Student

Students can:

- view and update personal profile information;
- view their current academic group;
- view their weekly schedule;
- view grades and teacher comments;
- track academic performance;
- browse university events;
- receive and manage notifications.

### Teacher

Teachers can:

- view only their assigned course offerings;
- view their teaching schedule;
- manage assignments for their courses;
- grade students from the corresponding academic group;
- update existing grades and comments;
- view events and personal notifications.

Teacher access is isolated so that one teacher cannot access another teacher's course offerings.

### Academic Manager

Academic managers can:

- manage faculties;
- manage departments;
- manage student groups;
- review student academic data;
- assign or change student groups;
- manage courses;
- create and manage course offerings;
- assign teachers to course offerings;
- create and edit lessons;
- manage university events.

### Administrator

Administrators are responsible for system access and security.

They can:

- view all user accounts;
- search and filter users;
- create staff accounts;
- create teacher accounts with teacher profiles;
- change user roles;
- block and unblock accounts;
- delete accounts;
- review the audit log;
- monitor security-sensitive activity.

Protected administrator and superuser accounts cannot be accidentally blocked, deleted, or demoted through the desktop interface.

---

## Technology Stack

### Backend

- Python
- Django
- Django REST Framework
- Simple JWT
- django-filter
- drf-spectacular
- MySQL
- python-dotenv

### Desktop Client

- Python
- PySide6
- Requests
- Qt Style Sheets (QSS)

### Infrastructure

- Docker
- Docker Compose
- MySQL 8
- Swagger / OpenAPI
- Git

---

## Architecture

StudentHub follows a client-server architecture.

```text
┌─────────────────────┐
│   PySide6 Client    │
│                     │
│  Student / Teacher  │
│ Manager / Admin UI  │
└──────────┬──────────┘
           │
           │ HTTP / JSON
           │ JWT Authentication
           ▼
┌─────────────────────┐
│ Django REST API     │
│                     │
│ DRF + Permissions   │
│ Services + Logging  │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│       MySQL         │
│                     │
│ Academic data       │
│ Users / Grades      │
│ Audit / Events      │
└─────────────────────┘
```

The backend is responsible for authentication, authorization, validation, business logic, database operations, audit logging, and API responses.

The desktop client communicates with the REST API and renders role-specific interfaces.

---

## Project Structure

```text
IPZ_Popovych/
├── backend/
│   ├── academic/
│   ├── audit/
│   ├── config/
│   ├── course/
│   ├── events/
│   ├── grades/
│   ├── notifications/
│   ├── schedule/
│   ├── user/
│   ├── manage.py
│   └── system_tests.py
│
├── client/
│   ├── api/
│   ├── models/
│   ├── styles/
│   ├── ui/
│   └── main.py
│
├── docker-compose.yml
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Main Backend Modules

| Module | Responsibility |
|---|---|
| `user` | Authentication, roles, profiles, user management |
| `academic` | Faculties, departments, student groups |
| `course` | Courses and course offerings |
| `schedule` | Lessons and weekly schedules |
| `grades` | Assignments and grades |
| `events` | University events |
| `notifications` | Personal notifications |
| `audit` | Security and business activity history |

---

## Role-Based Access

The backend does not rely only on hiding interface elements.

Permissions and querysets are enforced server-side.

Examples:

- students receive course offerings only for their current group;
- students see only their own grades;
- teachers receive only course offerings assigned to their teacher profile;
- teachers grade students from the appropriate academic context;
- academic managers manage academic structure and schedules;
- administrators manage accounts and system access;
- protected administrator accounts cannot perform unsafe operations on themselves.

---

## Database

The project uses MySQL.

The development database can be started with Docker Compose.

```powershell
docker compose up -d
```

The default development configuration uses a MySQL container exposed on port `3307`.

Example `.env`:

```env
SECRET_KEY=your-secret-key
DEBUG=True

MYSQL_DATABASE=studenthub_db
MYSQL_USER=studenthub_user
MYSQL_PASSWORD=studenthub_password
MYSQL_HOST=127.0.0.1
MYSQL_PORT=3307
```

Do not commit a real `.env` file.

Use `.env.example` as a template.

---

## Installation

### 1. Clone the repository

```powershell
git clone <repository-url>
cd IPZ_Popovych
```

### 2. Create a virtual environment

```powershell
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
pip install -r requirements.txt
```

### 4. Configure environment variables

Create `.env` in the project root using `.env.example` as a template.

### 5. Start MySQL

```powershell
docker compose up -d
```

### 6. Apply migrations

```powershell
cd backend
python manage.py migrate
```

### 7. Create an administrator if required

```powershell
python manage.py createsuperuser
```

---

## Running the Application

The backend and desktop client are started in separate terminals.

### Backend

From the project root:

```powershell
cd backend
python manage.py runserver
```

The API will be available at:

```text
http://127.0.0.1:8000/
```

### Desktop client

From the project root:

```powershell
python client/main.py
```

If the backend is unavailable, the client handles the connection error and displays an appropriate message instead of crashing.

---

## API Documentation

Interactive Swagger documentation is available while the backend is running:

```text
http://127.0.0.1:8000/api/docs/
```

The OpenAPI schema is generated with `drf-spectacular`.

---

## Authentication

StudentHub uses JWT authentication.

Main authentication endpoints include:

```text
POST /api/token/
POST /api/token/refresh/
```

After successful authentication, the desktop client stores the access and refresh tokens for the current session and sends the access token with protected API requests.

---

## Important API Areas

Examples of available API routes:

```text
/api/user/
/api/academic/
/api/course/
/api/schedule/
/api/grades/
/api/events/
/api/notifications/
```

The exact available operations and schemas can be reviewed in Swagger.

---

## Audit Logging

StudentHub maintains a database audit log for important actions.

Examples include:

- successful login;
- failed login;
- profile updates;
- role changes;
- account blocking;
- account unblocking;
- grade creation;
- grade updates;
- event creation.

Administrators can review these records from the desktop client.

Application logs are also written separately for server-side diagnostics.

---

## Automated Testing

The project contains an automated backend test suite covering authentication, permissions, role-based access, academic management, grades, and administration.

Tests are executed against an isolated in-memory SQLite database, so the development MySQL database is not modified.

Run:

```powershell
cd backend
python manage.py test system_tests --settings=config.test_settings -v 2
```

Current result:

```text
Ran 16 tests

OK
```

The suite includes tests for:

- successful authentication;
- failed authentication;
- blocked account login;
- administrator block and unblock operations;
- role changes;
- administrator self-protection;
- academic group management;
- student permission restrictions;
- teacher-specific course offering access;
- student group-specific course offering access;
- administrator access to all offerings;
- grade validation;
- valid grade creation;
- student grade isolation;
- teacher and teacher-profile creation.

---

## Validation and Error Handling

The system validates data both in the client and on the backend.

Examples:

- a grade cannot exceed an assignment's maximum score;
- duplicate student numbers are rejected;
- blocked accounts cannot authenticate;
- users cannot perform operations outside their assigned role;
- unavailable backend connections are handled by the desktop client;
- invalid API operations return readable error messages.

---

## User Interface

The desktop application uses a custom dark academic theme with red accents.

The interface includes:

- role-specific navigation;
- dashboards;
- data tables;
- editors and forms;
- detail dialogs;
- filtering and search;
- responsive layouts;
- separate QSS styling.

The client also uses Qt's model/view approach for selected data tables.

---

## Development Notes

Useful commands:

Check the Django project:

```powershell
cd backend
python manage.py check
```

Create migrations:

```powershell
python manage.py makemigrations
```

Apply migrations:

```powershell
python manage.py migrate
```

Run tests:

```powershell
python manage.py test system_tests --settings=config.test_settings -v 2
```

Stop Docker services:

```powershell
docker compose down
```

---

## Project Status

The current version includes:

- complete client-server communication;
- MySQL persistence;
- JWT authentication;
- four role-specific desktop workspaces;
- academic structure management;
- course and schedule management;
- assignments and gradebook;
- university events;
- notifications;
- administration and access control;
- audit logging;
- automated system tests.

---

## License

This project was developed for educational purposes as part of a Software Engineering course.
