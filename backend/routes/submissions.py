import os
import uuid
import shutil
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from sqlalchemy import desc
from pydantic import ValidationError

from backend.db.session import get_db
from backend.models.database import EvaluationSubmission
from backend.models.schemas import SubmissionCreate, SubmissionResponse, SubmissionType
from backend.services.evaluator import run_mock_evaluation
from backend.services.classifier import classify_ai_model

router = APIRouter(prefix="/submissions", tags=["submissions"])

UPLOAD_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "uploads"))
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("", response_model=SubmissionResponse, status_code=status.HTTP_201_CREATED)
async def create_submission(
    question: str = Form(...),
    ai_response: str = Form(...),
    reference_answer: Optional[str] = Form(None),
    source_document: Optional[str] = Form(None),
    submission_type: str = Form("single"),
    source_file: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db)
):
    # Perform validation via the Pydantic schema
    try:
        schema_input = SubmissionCreate(
            question=question,
            ai_response=ai_response,
            reference_answer=reference_answer if reference_answer else None,
            source_document=source_document if source_document else None,
            submission_type=SubmissionType(submission_type)
        )
    except ValidationError as e:
        errors = e.errors()
        err_msg = "; ".join([f"{err['loc'][0]}: {err['msg']}" for err in errors])
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=err_msg
        )

    final_source_document = schema_input.source_document

    # Handle file upload if present
    if source_file and source_file.filename:
        # Validate file extension
        ext = os.path.splitext(source_file.filename)[1].lower()
        if ext not in [".txt", ".pdf"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid file type. Only .txt and .pdf files are supported."
            )
        
        # Save file to upload directory
        file_id = str(uuid.uuid4())
        saved_filename = f"{file_id}_{source_file.filename}"
        saved_path = os.path.join(UPLOAD_DIR, saved_filename)
        
        try:
            with open(saved_path, "wb") as buffer:
                shutil.copyfileobj(source_file.file, buffer)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Could not save uploaded file: {str(e)}"
            )

        # Store the file path in source_document
        final_source_document = os.path.join("backend", "uploads", saved_filename)

    # Run evaluation
    eval_results = run_mock_evaluation(
        question=schema_input.question,
        ai_response=schema_input.ai_response,
        reference_answer=schema_input.reference_answer,
        source_document=final_source_document
    )

    # Run classification
    classifier_results = classify_ai_model(
        ai_response=schema_input.ai_response
    )

    # Create submission record
    db_submission = EvaluationSubmission(
        question=schema_input.question,
        ai_response=schema_input.ai_response,
        reference_answer=schema_input.reference_answer,
        source_document=final_source_document,
        submission_type=schema_input.submission_type.value,
        status=eval_results["status"],
        relevance_score=eval_results["relevance_score"],
        relevance_reasoning=eval_results["relevance_reasoning"],
        accuracy_score=eval_results["accuracy_score"],
        accuracy_reasoning=eval_results["accuracy_reasoning"],
        hallucination_score=eval_results["hallucination_score"],
        hallucination_reasoning=eval_results["hallucination_reasoning"],
        completeness_score=eval_results["completeness_score"],
        completeness_reasoning=eval_results["completeness_reasoning"],
        overall_score=eval_results["overall_score"],
        verdict=eval_results["verdict"],
        detected_model=classifier_results["detected_model"],
        model_confidence=classifier_results["model_confidence"],
        model_category=classifier_results["model_category"],
        model_explanation=classifier_results["model_explanation"]
    )
    
    db.add(db_submission)
    db.commit()
    db.refresh(db_submission)
    return db_submission

@router.get("/{submission_id}", response_model=SubmissionResponse)
def get_submission(submission_id: str, db: Session = Depends(get_db)):
    db_submission = db.query(EvaluationSubmission).filter(EvaluationSubmission.id == submission_id).first()
    if not db_submission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Submission with ID {submission_id} not found."
        )
    return db_submission

@router.get("", response_model=List[SubmissionResponse])
def list_submissions(skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    submissions = db.query(EvaluationSubmission).order_by(desc(EvaluationSubmission.created_at)).offset(skip).limit(limit).all()
    return submissions
