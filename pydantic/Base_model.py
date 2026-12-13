# from pydantic import BaseModel


# class employee(BaseModel):
#     name: str
#     age: int
#     department: str
#     salary: float

# employee1 = employee(name="John Doe", age=30, department="IT", salary="60000")

# print(employee1)

# from pydantic import BaseModel, Field

# class Employee(BaseModel):
#     name: str = Field(max_length=50, description="The employee's full name")
#     age: int = Field(gt=20, description="The employee's age (must be positive)")
#     department: str = Field(description="The department the employee works in")
#     salary: float = Field(gt=0, description="The employee's salary (must be positive)")

# employee1 = Employee(name="John Doe", age=-30, department="IT", salary=60000.0)

# print(employee1)

from pydantic import BaseModel, ConfigDict, Field

class Employee(BaseModel):
    model_config = ConfigDict(
        extra = "forbid",
        str_strip_whitespace = True,
        validate_assignment = True,
        )
    name: str = Field(max_length=50, description="The employee's full name")
    employee_id: int = Field(gt=0, frozen=True, description="Employee ID (cannot be changed)")


employee1 = Employee(
    name="   John Doe   ",
    employee_id=101,
)

print(employee1)
print(f"Employee name after whitespace removal: {employee1.name}")
