# College Library Management System

A full-stack web application built with **Django**, **MySQL**, and **Vanilla HTML/CSS/JS**.
This system demonstrates advanced Database capabilities including Stored Procedures, Triggers, Views, and Transactions.

## Features

- **Authentication**: Librarian login/logout.
- **Students**: Manage student records.
- **Books**: Manage book inventory.
- **Issue System**: Issue books to students (uses Stored Procedures).
- **Return System**: Return books and automatically calculate Late Fees (uses Database Triggers).
- **Reports**: Dashboard with real-time statistics.
- **Search**: Search students and books.
- **Active Issues**: View currently issued books (uses Database View).

## Tech Stack

- **Backend**: Django 6.0
- **Database**: MySQL (using `pymysql` driver)
- **Frontend**: HTML5, CSS3 (Dark/Glassmorphism theme), JavaScript
- **Database Features Used**:
    - Primary/Foreign Keys
    - Joins
    - Aggregations
    - Views (`active_issues`)
    - Stored Procedures (`issue_book`)
    - Triggers (`calculate_fine_on_return`)

## Setup Instructions

### Prerequisites
- Python 3.10+
- MySQL Server

### 1. Database Setup
Ensure your MySQL server is running. The system expects a database named `project1` with user `root` and password `root`.
(Note: The application is configured to automatically create the database if you used the provided scripts).

### 2. Installation
1. Clone the repository (or go to project directory).
2. Install dependencies:
   ```bash
   pip install django pymysql cryptography
   ```

### 3. Initialize Application
Run the following commands to set up the database, migrations, and custom SQL objects:

```bash
# Create Database
python create_db.py

# Apply Django Migrations
python manage.py makemigrations library_app
python manage.py migrate

# Create Admin User (admin/admin)
python create_admin.py

# Install Triggers, Procedures, and Views
python run_custom_sql.py
```

### 4. Run Server
```bash
python manage.py runserver
```

### 5. Access
Open your browser and navigate to:
`http://127.0.0.1:8000/`

**Login Credentials**:
- Username: `admin`
- Password: `admin`

## Database Architecture

- `students`: Stores student info.
- `books`: Stores book info and quantities.
- `issues`: Links students and books with dates.
- `fines`: Stores fine amounts for late returns.
- `active_issues` (VIEW): Read-only view of unreturned books.
- `issue_book` (PROCEDURE): Handles logic for checking availability and creating issue record.
- `calculate_fine_on_return` (TRIGGER): Automatically calculates fine when a book is returned late.
