from typing import List

from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from config.database import Base, engine, get_db
from config.logger import get_logger
import models  # noqa: F401  (registers both tables with SQLAlchemy)
from schemas.employee_schema import EmployeeCreate, EmployeeResponse, EmployeeUpdate
from schemas.department_schema import (
    EmployeeWithDepartment,
    DepartmentCreate,
    DepartmentResponse,
    DepartmentUpdate,
    DepartmentWithEmployees,
)
from services import employee_service, department_service

logger = get_logger("main")

# Creates the tables in MySQL if they don't exist yet (the database itself must exist).
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Employee and Department Management System",
    description="Manage departments and their employees. Each department can have many employees.",
    version="1.0.0",
)


# ---------- Global exception handlers ----------

@app.exception_handler(SQLAlchemyError)
async def sqlalchemy_error_handler(request: Request, exc: SQLAlchemyError):
    logger.error("Database error on %s %s: %s", request.method, request.url.path, exc)
    return JSONResponse(status_code=500, content={"detail": "Internal database error"})


@app.exception_handler(Exception)
async def unexpected_error_handler(request: Request, exc: Exception):
    logger.exception("Unexpected error on %s %s", request.method, request.url.path)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


@app.get("/", tags=["Health"])
def home():
    return {"message": "Employee and Department Management System is running. Open /docs for Swagger UI."}


# ---------- Department endpoints (1-5) ----------

@app.post("/departments", response_model=DepartmentResponse, status_code=201, tags=["Departments"])
def create_department(data: DepartmentCreate, db: Session = Depends(get_db)):
    return department_service.create_department(db, data)


@app.get("/departments", response_model=List[DepartmentResponse], tags=["Departments"])
def get_all_departments(db: Session = Depends(get_db)):
    return department_service.get_all_departments(db)


@app.get("/departments/{department_id}", response_model=DepartmentWithEmployees, tags=["Departments"])
def get_department(department_id: int, db: Session = Depends(get_db)):
    return department_service.get_department_or_404(db, department_id)


@app.put("/departments/{department_id}", response_model=DepartmentResponse, tags=["Departments"])
def update_department(department_id: int, data: DepartmentUpdate, db: Session = Depends(get_db)):
    return department_service.update_department(db, department_id, data)


@app.delete("/departments/{department_id}", tags=["Departments"])
def delete_department(department_id: int, db: Session = Depends(get_db)):
    return department_service.delete_department(db, department_id)


# ---------- Employee endpoints (6-10) ----------

@app.post("/employees", response_model=EmployeeResponse, status_code=201, tags=["Employees"])
def create_employee(data: EmployeeCreate, db: Session = Depends(get_db)):
    return employee_service.create_employee(db, data)


@app.get("/employees", response_model=List[EmployeeResponse], tags=["Employees"])
def get_all_employees(db: Session = Depends(get_db)):
    return employee_service.get_all_employees(db)


@app.get("/employees/{employee_id}", response_model=EmployeeWithDepartment, tags=["Employees"])
def get_employee(employee_id: int, db: Session = Depends(get_db)):
    return employee_service.get_employee_or_404(db, employee_id)


@app.put("/employees/{employee_id}", response_model=EmployeeResponse, tags=["Employees"])
def update_employee(employee_id: int, data: EmployeeUpdate, db: Session = Depends(get_db)):
    return employee_service.update_employee(db, employee_id, data)


@app.delete("/employees/{employee_id}", tags=["Employees"])
def delete_employee(employee_id: int, db: Session = Depends(get_db)):
    return employee_service.delete_employee(db, employee_id)
