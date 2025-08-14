# Flask Task Manager

A simple task management application built with Flask, featuring user authentication, role-based access control (Admin & Member), task sharing, and Swagger API documentation.

---

## 🚀 Getting Started

### 0 Clone the Repository

```bash
git clone https://github.com/HarshTondak/task-manager-flask.git
cd task-manager-flask
```

### 1 Create and Activate Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment (Windows)
.\venv\Scripts\activate

# Activate virtual environment (Mac/Linux)
source venv/bin/activate
```

### 2 Install Dependencies

```bash
pip install -r requirements.txt
```

### 3 Run the application

```bash
python app.py

The app will be available at: http://127.0.0.1:5000
```

### 4 Swagger API Documentation

```bash
Swagger is available at: http://127.0.0.1:5000/apidocs
```

### 5 Running the Tests

```bash
python -m pytest tests/
```

## 🚀 Features List

```bash
Task Management (CRUD)

    - Create, Read, Update, Delete tasks.

    - Tasks have fields: id, title, description, completed, created_at, updated_at.

User Authentication

    - Register and login functionality.

    - Session-based authentication.

    - Only authenticated users can create, update, or delete tasks.

Role-Based Access Control

    - Admin and regular user roles with different permissions.

    - Admin panel access for user and task management.

Pagination & Filtering (my tasks and shared tasks)

Swagger API Documentation

Unit Testing

    - Tests for all API endpoints to ensure correctness.
```
