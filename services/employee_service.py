from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from config.logger import get_logger
from models.employee_model import Employee
from models.department_model import Department
from schemas.employee_schema import EmployeeCreate, EmployeeUpdate

logger = get_logger(__name__)


def check_department_is_usable(db: Session, department_id: int) -> None:
    """Business rules: the department must exist and must be Active."""
    department = db.query(Department).filter(Department.department_id == department_id).first()
    if department is None:
        raise HTTPException(status_code=404, detail=f"Department with id {department_id} not found")
    if department.status != "Active":
        raise HTTPException(
            status_code=400,
            detail=f"Cannot assign employee to inactive department {department_id}",
        )


def get_employee_or_404(db: Session, employee_id: int) -> Employee:
    employee = db.query(Employee).filter(Employee.employee_id == employee_id).first()
    if employee is None:
        logger.warning("Employee %s not found", employee_id)
        raise HTTPException(status_code=404, detail=f"Employee with id {employee_id} not found")
    return employee


def create_employee(db: Session, data: EmployeeCreate) -> Employee:
    check_department_is_usable(db, data.department_id)

    employee = Employee(**data.model_dump())
    try:
        db.add(employee)
        db.commit()
        db.refresh(employee)
    except IntegrityError as e:
        db.rollback()
        logger.error("Integrity error creating employee: %s", e.orig)
        raise HTTPException(status_code=400, detail="Employee violates a database constraint")
    except SQLAlchemyError as e:
        db.rollback()
        logger.error("Database error creating employee: %s", e)
        raise HTTPException(status_code=500, detail="Database error while creating employee")

    logger.info("Created employee %s for department %s", employee.employee_id, employee.department_id)
    return employee


def get_all_employees(db: Session) -> list[Employee]:
    return db.query(Employee).order_by(Employee.employee_id).all()


def update_employee(db: Session, employee_id: int, data: EmployeeUpdate) -> Employee:
    employee = get_employee_or_404(db, employee_id)
    updates = data.model_dump(exclude_none=True)
    if not updates:
        raise HTTPException(status_code=400, detail="No fields provided to update")

    # Moving the employee to a different department? Same rules as creating one.
    new_parent_id = updates.get("department_id")
    if new_parent_id is not None and new_parent_id != employee.department_id:
        check_department_is_usable(db, new_parent_id)

    for field, value in updates.items():
        setattr(employee, field, value)

    try:
        db.commit()
        db.refresh(employee)
    except IntegrityError as e:
        db.rollback()
        logger.error("Integrity error updating employee %s: %s", employee_id, e.orig)
        raise HTTPException(status_code=400, detail="Employee violates a database constraint")
    except SQLAlchemyError as e:
        db.rollback()
        logger.error("Database error updating employee %s: %s", employee_id, e)
        raise HTTPException(status_code=500, detail="Database error while updating employee")

    logger.info("Updated employee %s", employee_id)
    return employee


def delete_employee(db: Session, employee_id: int) -> dict:
    employee = get_employee_or_404(db, employee_id)
    try:
        db.delete(employee)
        db.commit()
    except SQLAlchemyError as e:
        db.rollback()
        logger.error("Database error deleting employee %s: %s", employee_id, e)
        raise HTTPException(status_code=500, detail="Database error while deleting employee")

    logger.info("Deleted employee %s", employee_id)
    return {"message": f"Employee {employee_id} deleted successfully"}
