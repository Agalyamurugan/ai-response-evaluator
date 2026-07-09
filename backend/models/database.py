import datetime
import uuid
from sqlalchemy import String, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from backend.db.session import Base

class EvaluationSubmission(Base):
    __tablename__ = "evaluation_submissions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    question: Mapped[str] = mapped_column(String(10000), nullable=False)
    ai_response: Mapped[str] = mapped_column(String(10000), nullable=False)
    reference_answer: Mapped[str] = mapped_column(String(10000), nullable=True)
    source_document: Mapped[str] = mapped_column(String(10000), nullable=True)
    submission_type: Mapped[str] = mapped_column(String(50), default="single", nullable=False)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.utcnow, nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="pending", nullable=False)

    # Evaluation results
    relevance_score: Mapped[float] = mapped_column(nullable=True)
    relevance_reasoning: Mapped[str] = mapped_column(String(2000), nullable=True)
    
    accuracy_score: Mapped[float] = mapped_column(nullable=True)
    accuracy_reasoning: Mapped[str] = mapped_column(String(2000), nullable=True)
    
    hallucination_score: Mapped[float] = mapped_column(nullable=True)
    hallucination_reasoning: Mapped[str] = mapped_column(String(2000), nullable=True)
    
    completeness_score: Mapped[float] = mapped_column(nullable=True)
    completeness_reasoning: Mapped[str] = mapped_column(String(2000), nullable=True)
    
    overall_score: Mapped[float] = mapped_column(nullable=True)
    verdict: Mapped[str] = mapped_column(String(100), nullable=True)

    # Model classification results
    detected_model: Mapped[str] = mapped_column(String(100), nullable=True)
    model_confidence: Mapped[float] = mapped_column(nullable=True)
    model_category: Mapped[str] = mapped_column(String(100), nullable=True)
    model_explanation: Mapped[str] = mapped_column(String(1000), nullable=True)
