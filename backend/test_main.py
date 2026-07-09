import os
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.main import app
from backend.db.session import Base, get_db

# Setup test database (in-memory SQLite)
SQLALCHEMY_DATABASE_URL = "sqlite://"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

def test_create_valid_submission():
    response = client.post(
        "/submissions",
        data={
            "question": "What is 2+2?",
            "ai_response": "2+2 is equal to 4.",
            "reference_answer": "4",
            "source_document": "Basic arithmetic math rules.",
            "submission_type": "single"
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert "id" in data
    assert data["question"] == "What is 2+2?"
    assert data["ai_response"] == "2+2 is equal to 4."
    assert data["reference_answer"] == "4"
    assert data["source_document"] == "Basic arithmetic math rules."
    assert data["submission_type"] == "single"
    assert data["status"] == "evaluated"
    assert "detected_model" in data
    assert "model_confidence" in data
    assert "model_category" in data
    assert "model_explanation" in data

def test_create_submission_missing_required():
    # Missing ai_response (FastAPI/Pydantic returns 422 automatically for missing fields in forms)
    response = client.post(
        "/submissions",
        data={
            "question": "What is 2+2?",
            "submission_type": "single"
        }
    )
    assert response.status_code == 422

    # Empty question (Triggers our custom validator check)
    response = client.post(
        "/submissions",
        data={
            "question": "   ",
            "ai_response": "Some response",
            "submission_type": "single"
        }
    )
    assert response.status_code == 422
    assert "Field cannot be empty" in response.json()["detail"]

def test_create_submission_oversized_input():
    oversized_text = "A" * 10001
    response = client.post(
        "/submissions",
        data={
            "question": oversized_text,
            "ai_response": "Some response",
            "submission_type": "single"
        }
    )
    assert response.status_code == 422
    assert "should have at most 10000 characters" in response.json()["detail"] or "string_too_long" in response.json()["detail"]

def test_create_submission_with_file():
    # Simple txt file upload
    file_content = b"This is a test source document content."
    response = client.post(
        "/submissions",
        data={
            "question": "Test question?",
            "ai_response": "Test response",
            "submission_type": "single"
        },
        files={
            "source_file": ("test_file.txt", file_content, "text/plain")
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert "id" in data
    assert "backend" in data["source_document"]
    assert "uploads" in data["source_document"]
