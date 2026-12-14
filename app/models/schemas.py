from typing import Literal

from pydantic import BaseModel


class InputValidationResult(BaseModel):
    allowed: bool
    risk_level: Literal["low", "medium", "high"]
    reasons: list[str]
    input_length: int

class OutputValidationResult(BaseModel):
    allowed: bool
    risk_level: Literal["low", "medium", "high"]
    reasons: list[str]
    detected_categories: list[str]
    output_length: int