from typing import Literal

from pydantic import BaseModel, Field

class InsuranceInput(BaseModel):
    age: int = Field(..., ge=0, le=120)
    sex: Literal['female', 'male']
    bmi: float = Field(..., gt=0, le=100)
    children: int = Field(..., ge=0, le=20)
    smoker: Literal['yes', 'no']
    region: Literal['northeast', 'northwest', 'southeast', 'southwest']