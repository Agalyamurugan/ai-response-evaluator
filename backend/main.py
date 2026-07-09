import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from backend.db.session import engine, Base
from backend.routes.submissions import router as submissions_router

# Initialize database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI Response Evaluation System - Backend API",
    description="Module 1: Evaluation Input Module - captures and persists evaluations.",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For local development Streamlit connection
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure uploads directory exists
UPLOAD_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "uploads"))
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Mount uploads static files to allow access if needed
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

# Include routers
app.include_router(submissions_router)

@app.get("/")
def read_root():
    return {
        "message": "Welcome to AI Response Evaluation System API",
        "docs_url": "/docs",
        "status": "healthy"
    }
