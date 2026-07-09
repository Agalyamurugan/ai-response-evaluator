from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field, field_validator, ConfigDict

class SubmissionType(str, Enum):
    SINGLE = "single"
    BATCH = "batch"

class SubmissionStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    EVALUATED = "evaluated"

class SubmissionCreate(BaseModel):
    question: str = Field(..., max_length=10000, description="The evaluation question")
    ai_response: str = Field(..., max_length=10000, description="The AI's generated response")
    reference_answer: Optional[str] = Field(None, max_length=10000, description="Reference answer for evaluation")
    source_document: Optional[str] = Field(None, max_length=10000, description="Source document content or file path")
    submission_type: SubmissionType = Field(SubmissionType.SINGLE, description="Type of submission")

    @field_validator("question", "ai_response")
    @classmethod
    def check_not_empty(cls, v: str) -> str:
        v_stripped = v.strip()
        if not v_stripped:
            raise ValueError("Field cannot be empty or contain only whitespace.")
        return v_stripped

    @field_validator("reference_answer", "source_document")
    @classmethod
    def sanitize_optional(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            v_stripped = v.strip()
            return v_stripped if v_stripped else None
        return v

class SubmissionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    question: str
    ai_response: str
    reference_answer: Optional[str]
    source_document: Optional[str]
    submission_type: SubmissionType
    created_at: datetime
    status: SubmissionStatus
    
    # Evaluation results (optional in response)
    relevance_score: Optional[float] = None
    relevance_reasoning: Optional[str] = None
    accuracy_score: Optional[float] = None
    accuracy_reasoning: Optional[str] = None
    hallucination_score: Optional[float] = None
    hallucination_reasoning: Optional[str] = None
    completeness_score: Optional[float] = None
    completeness_reasoning: Optional[str] = None
    overall_score: Optional[float] = None
    verdict: Optional[str] = None
    
    # Model classification results
    detected_model: Optional[str] = None
    model_confidence: Optional[float] = None
    model_category: Optional[str] = None
    model_explanation: Optional[str] = None
