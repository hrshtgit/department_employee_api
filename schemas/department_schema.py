from typing import List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

from schemas.employee_schema import EmployeeResponse


class DepartmentCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    department_name: str = Field(..., min_length=2, max_length=100)
    description: Optional[str] = Field(None, max_length=255)
    status: Literal["Active", "Inactive"] = "Active"


class DepartmentUpdate(BaseModel):
    """Every field is optional: send only what you want to change."""

    model_config = ConfigDict(str_strip_whitespace=True)

    department_name: Optional[str] = Field(None, min_length=2, max_length=100)
    description: Optional[str] = Field(None, max_length=255)
    status: Optional[Literal["Active", "Inactive"]] = None


class DepartmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    department_id: int
    department_name: str
    description: Optional[str] = None
    status: str


class DepartmentWithEmployees(DepartmentResponse):
    """GET /departments/{id} -> the department plus all of its employees."""

    employees: List[EmployeeResponse] = []


class EmployeeWithDepartment(EmployeeResponse):
    """GET /employees/{id} -> the employee plus its department.

    Kept in this file (not in employee_schema.py) so the two schema files
    don't import each other, which would cause a circular import.
    """

    department: DepartmentResponse
