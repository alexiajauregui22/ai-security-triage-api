import logging
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, ValidationError

from app.ai_client import AIServiceError, analyze_finding

logging.basicConfig(level=logging.INFO)

app = FastAPI(title="AI Security Triage API", version="1.1.0")


class FindingRequest(BaseModel):
    text: str = Field(..., min_length=10, max_length=2000, description="Security finding to analyze")


class FindingResponse(BaseModel):
    severity: Literal["Critical", "High", "Medium", "Low"]
    summary: str
    recommendation: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/analyze", response_model=FindingResponse)
def analyze(request: FindingRequest):
    try:
        result = analyze_finding(request.text)
    except AIServiceError:
        raise HTTPException(status_code=503, detail="AI service unavailable")

    try:
        return FindingResponse(**result)
    except (ValidationError, TypeError):
        raise HTTPException(status_code=502, detail="Invalid response from AI model")
