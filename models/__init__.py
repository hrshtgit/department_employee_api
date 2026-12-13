# Importing both models here makes sure SQLAlchemy knows about both tables
# before it builds the relationship between them.
from models.department_model import Department
from models.employee_model import Employee

__all__ = ["Department", "Employee"]
