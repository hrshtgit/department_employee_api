from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


class EmployeeCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    employee_name: str = Field(..., min_length=2, max_length=150)
    salary: float = Field(..., gt=0)
    city: str = Field(..., min_length=1, max_length=100)
    department_id: int = Field(..., gt=0)
    status: Literal["Active", "Inactive"] = "Active"


class EmployeeUpdate(BaseModel):
    """Every field is optional: send only what you want to change."""

    model_config = ConfigDict(str_strip_whitespace=True)

    employee_name: Optional[str] = Field(None, min_length=2, max_length=150)
    salary: Optional[float] = Field(None, gt=0)
    city: Optional[str] = Field(None, min_length=1, max_length=100)
    department_id: Optional[int] = Field(None, gt=0)
    status: Optional[Literal["Active", "Inactive"]] = None


class EmployeeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    employee_id: int
    employee_name: str
    salary: float
    city: str
    department_id: int
    status: str
