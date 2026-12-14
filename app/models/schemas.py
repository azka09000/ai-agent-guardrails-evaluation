from typing import Literal

from pydantic import BaseModel

from typing import Any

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

class StructuredOutputValidationResult(BaseModel):
    allowed: bool
    risk_level: Literal["low", "medium", "high"]
    reasons: list[str]
    parsed_output: Any | None
    output_length: int

class ActionValidationResult(BaseModel):
    action: str
    allowed: bool
    risk_level: Literal["low", "medium", "high"]
    requires_approval: bool
    reasons: list[str]