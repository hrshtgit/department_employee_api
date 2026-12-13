# Employee and Department Management System

Manage departments and their employees. Each department can have many employees.

REST API built with **FastAPI, SQLAlchemy ORM, MySQL and Pydantic**, with logging, validation and exception handling.

## Folder structure

```
config/     database.py (engine + session), settings.py (.env values), logger.py
models/     SQLAlchemy tables + the one-to-many relationship
schemas/    Pydantic request / response models
services/   business rules and CRUD logic
logs/       application.log
main.py     FastAPI app with all 10 endpoints
```

## Endpoints

| # | Method | Endpoint | Description |
|---|---|---|---|
| 1 | POST | `/departments` | Create a department |
| 2 | GET | `/departments` | Get all departments |
| 3 | GET | `/departments/{department_id}` | Get a department with its employees |
| 4 | PUT | `/departments/{department_id}` | Update a department |
| 5 | DELETE | `/departments/{department_id}` | Delete a department (blocked if it has employees) |
| 6 | POST | `/employees` | Create a employee |
| 7 | GET | `/employees` | Get all employees |
| 8 | GET | `/employees/{employee_id}` | Get a employee with its department |
| 9 | PUT | `/employees/{employee_id}` | Update a employee |
| 10 | DELETE | `/employees/{employee_id}` | Delete a employee |

Status codes: 200 OK, 201 created, 400 business rule failed, 404 not found, 409 duplicate or delete conflict, 422 validation failed, 500 database error.

## Run it

1. Create the database in MySQL:
   ```sql
   CREATE DATABASE hr_db;
   ```
2. Put your MySQL password in `.env`.
3. Install and start:
   ```bash
   python3 -m venv venv
   source venv/bin/activate        # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   uvicorn main:app --reload
   ```
4. Open http://127.0.0.1:8000/docs and try the endpoints. Create departments before employees.
