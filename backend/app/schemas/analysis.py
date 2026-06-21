from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, model_validator


class AnalysisRequest(BaseModel):
    text: str | None = Field(default=None, min_length=50)
    file_id: int | None = None
    user_email: str | None = Field(default=None, max_length=255)
    user_full_name: str | None = Field(default=None, max_length=255)
    candidate_name: str | None = Field(default=None, max_length=255)

    @model_validator(mode="after")
    def validate_source(self) -> "AnalysisRequest":
        if not self.text and not self.file_id:
            raise ValueError("Provide either text or file_id")
        return self


class AnalysisCreate(BaseModel):
    user_id: int | None = None
    file_id: int | None = None
    candidate_name: str | None = None
    profession: str
    level: str
    score: float
    summary: str
    skills: list[str]
    missing_skills: list[str]
    recommended_jobs: list[dict[str, Any]]
    llm_feedback: dict[str, Any]


class AnalysisResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int | None
    file_id: int | None
    candidate_name: str | None
    profession: str
    level: str
    score: float
    summary: str
    skills: list[str]
    missing_skills: list[str]
    recommended_jobs: list[dict[str, Any]]
    llm_feedback: dict[str, Any]
    created_at: datetime


class AnalysisSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    candidate_name: str | None
    profession: str
    level: str
    score: float
    skills: list[str]
    created_at: datetime

