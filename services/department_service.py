from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from config.logger import get_logger
from models.employee_model import Employee
from models.department_model import Department
from schemas.department_schema import DepartmentCreate, DepartmentUpdate

logger = get_logger(__name__)


def get_department_or_404(db: Session, department_id: int) -> Department:
    department = db.query(Department).filter(Department.department_id == department_id).first()
    if department is None:
        logger.warning("Department %s not found", department_id)
        raise HTTPException(status_code=404, detail=f"Department with id {department_id} not found")
    return department


def create_department(db: Session, data: DepartmentCreate) -> Department:
    duplicate = db.query(Department).filter(Department.department_name == data.department_name).first()
    if duplicate:
        raise HTTPException(status_code=409, detail=f"Department name '{data.department_name}' already exists")

    department = Department(**data.model_dump())
    try:
        db.add(department)
        db.commit()
        db.refresh(department)
    except IntegrityError as e:
        db.rollback()
        logger.error("Integrity error creating department: %s", e.orig)
        raise HTTPException(status_code=409, detail="Department name already exists")
    except SQLAlchemyError as e:
        db.rollback()
        logger.error("Database error creating department: %s", e)
        raise HTTPException(status_code=500, detail="Database error while creating department")

    logger.info("Created department %s", department.department_id)
    return department


def get_all_departments(db: Session) -> list[Department]:
    return db.query(Department).order_by(Department.department_id).all()


def update_department(db: Session, department_id: int, data: DepartmentUpdate) -> Department:
    department = get_department_or_404(db, department_id)
    updates = data.model_dump(exclude_none=True)
    if not updates:
        raise HTTPException(status_code=400, detail="No fields provided to update")

    new_name = updates.get("department_name")
    if new_name and new_name != department.department_name:
        duplicate = db.query(Department).filter(Department.department_name == new_name).first()
        if duplicate:
            raise HTTPException(status_code=409, detail=f"Department name '{new_name}' already exists")

    for field, value in updates.items():
        setattr(department, field, value)

    try:
        db.commit()
        db.refresh(department)
    except IntegrityError as e:
        db.rollback()
        logger.error("Integrity error updating department %s: %s", department_id, e.orig)
        raise HTTPException(status_code=409, detail="Department name already exists")
    except SQLAlchemyError as e:
        db.rollback()
        logger.error("Database error updating department %s: %s", department_id, e)
        raise HTTPException(status_code=500, detail="Database error while updating department")

    logger.info("Updated department %s", department_id)
    return department


def delete_department(db: Session, department_id: int) -> dict:
    department = get_department_or_404(db, department_id)

    child_count = db.query(Employee).filter(Employee.department_id == department_id).count()
    if child_count > 0:
        raise HTTPException(
            status_code=409,
            detail=f"Cannot delete department {department_id}: it still has {child_count} employee(s)",
        )

    try:
        db.delete(department)
        db.commit()
    except SQLAlchemyError as e:
        db.rollback()
        logger.error("Database error deleting department %s: %s", department_id, e)
        raise HTTPException(status_code=500, detail="Database error while deleting department")

    logger.info("Deleted department %s", department_id)
    return {"message": f"Department {department_id} deleted successfully"}
