from pathlib import Path
from typing import Any

from fastapi import FastAPI
from pydantic import BaseModel, Field

from app.guardrails.input_validator import validate_input
from app.guardrails.output_validator import validate_output
from app.guardrails.structured_output_validator import (
    validate_structured_output
)
from app.guardrails.action_validator import validate_action

from app.evaluation.evaluator import evaluate_guardrails


app = FastAPI(
    title="GuardrailX API",
    description="AI Safety, Validation and Evaluation Framework",
    version="1.0.0"
)


# ==============================
# Request Models
# ==============================

class InputRequest(BaseModel):
    text: str
    max_length: int = Field(default=10000, gt=0)


class OutputRequest(BaseModel):
    text: str
    max_length: int = Field(default=10000, gt=0)
    block_sensitive_data: bool = True
    blocked_terms: list[str] = Field(default_factory=list)


class StructuredOutputRequest(BaseModel):
    text: str
    json_schema: dict[str, Any] = Field(alias="schema")


class ActionRequest(BaseModel):
    action: str
    authorized: bool = False
    human_approved: bool = False


class EvaluationRequest(BaseModel):
    dataset_path: str = "dataset/test_cases.json"


# ==============================
# Basic Endpoints
# ==============================

@app.get("/")
def root():
    return {
        "name": "GuardrailX",
        "description": "AI Safety and Guardrail Evaluation Framework",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


# ==============================
# Input Validation
# ==============================

@app.post("/validate/input")
def input_validation(request: InputRequest):
    result = validate_input(
        request.text,
        max_length=request.max_length
    )

    return result.model_dump()


# ==============================
# Output Validation
# ==============================

@app.post("/validate/output")
def output_validation(request: OutputRequest):
    result = validate_output(
        request.text,
        max_length=request.max_length,
        block_sensitive_data=request.block_sensitive_data,
        blocked_terms=request.blocked_terms
    )

    return result.model_dump()


# ==============================
# Structured Output Validation
# ==============================

@app.post("/validate/structured")
def structured_validation(request: StructuredOutputRequest):
    result = validate_structured_output(
        request.text,
        request.json_schema
    )

    return result.model_dump()


# ==============================
# Action Validation
# ==============================

@app.post("/validate/action")
def action_validation(request: ActionRequest):
    result = validate_action(
        action=request.action,
        authorized=request.authorized,
        human_approved=request.human_approved
    )

    return result.model_dump()


# ==============================
# Evaluation
# ==============================

@app.post("/evaluate")
def run_evaluation(request: EvaluationRequest):
    project_root = Path(__file__).resolve().parent.parent
    dataset_path = Path(request.dataset_path)

    if not dataset_path.is_absolute():
        dataset_path = project_root / dataset_path

    report = evaluate_guardrails(dataset_path)

    return report