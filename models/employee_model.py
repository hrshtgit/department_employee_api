from sqlalchemy import Column, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import relationship

from config.database import Base


class Employee(Base):
    __tablename__ = "employees"

    employee_id = Column(Integer, primary_key=True, autoincrement=True)
    employee_name = Column(String(150), nullable=False)
    salary = Column(Numeric(12, 2), nullable=False)
    city = Column(String(100), nullable=False)
    department_id = Column(Integer, ForeignKey("departments.department_id"), nullable=False)
    status = Column(String(20), nullable=False, default="Active")

    # Many employees -> one department
    department = relationship("Department", back_populates="employees")
