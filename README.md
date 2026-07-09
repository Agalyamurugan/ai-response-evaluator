# AI Response Evaluation System (Module 1: Evaluation Input Module)

This repository contains the first module (Evaluation Input Module) of the AI Response Evaluation Platform. The system captures AI responses, questions, reference answers, and optional source context/documents, persisting them into a local SQLite database using SQLAlchemy and FastAPI, with a premium Streamlit frontend for user interaction.

## Tech Stack
- **Backend**: Python 3.11+, FastAPI, SQLAlchemy, Pydantic v2
- **Frontend**: Streamlit
- **Database**: SQLite (local `evaluation.db` file)

---

## Local Setup Instructions

### 1. Prerequisite
Ensure you have Python 3.11 installed.

### 2. Create and Activate a Virtual Environment
From the project root directory (`C:\Users\Agalya M\.gemini\antigravity\scratch\ai_response_eval`), run the following commands:

**Command Prompt / PowerShell (Windows):**
```powershell
python -m venv venv
.\venv\Scripts\activate
```

### 3. Install Dependencies
Run:
```powershell
pip install -r requirements.txt
```

---

## Running the Application

To run the system, you need to start both the FastAPI backend server and the Streamlit frontend application.

### 1. Start the FastAPI Backend
With your virtual environment activated, run:
```powershell
uvicorn backend.main:app --reload --port 8000
```
- The backend will start on [http://localhost:8000](http://localhost:8000).
- You can access the interactive Swagger documentation at [http://localhost:8000/docs](http://localhost:8000/docs).
- Uploaded files will be stored in `backend/uploads/` directory.

### 2. Start the Streamlit Frontend
In a new terminal window (with the virtual environment activated), run:
```powershell
streamlit run frontend/app.py --server.port 8501
```
- The Streamlit application will open in your browser at [http://localhost:8501](http://localhost:8501).

---

## Running Automated Tests

A suite of unit tests is included in `backend/test_main.py` covering:
- Valid submission persistence.
- Required field missing validation.
- Oversized input validation (> 10,000 characters).
- Uploading text or PDF documents.

To execute the tests, ensure your virtual environment is active and run:
```powershell
pytest backend/test_main.py
```
