from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import List, Optional
import os
import uuid
import shutil
import json
from datetime import datetime

# Import local modules
from app.document_processor import process_document
from app.models.event import Event, EventResponse
from app.utils.file_validator import validate_file
from app.utils.security import scan_file, sanitize_filename

app = FastAPI(
    title="SoF Event Extractor API",
    description="API for extracting port operation events from Statement of Facts documents",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create upload directory if it doesn't exist
UPLOAD_DIR = "./uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@app.get("/")
async def read_root():
    return {"message": "SoF Event Extractor API is running"}


@app.post("/upload/", response_model=EventResponse)
async def upload_file(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    confidence_threshold: float = Form(0.7)
):
    # Validate file format
    if not validate_file(file):
        raise HTTPException(status_code=400, detail="Invalid file format. Only PDF and DOCX are supported.")
    
    # Generate a unique filename
    original_filename = file.filename
    safe_filename = sanitize_filename(original_filename)
    unique_filename = f"{uuid.uuid4()}_{safe_filename}"
    file_path = os.path.join(UPLOAD_DIR, unique_filename)
    
    # Save the uploaded file
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error saving file: {str(e)}")
    
    # Scan file for viruses (in production)
    # if not scan_file(file_path):
    #     os.remove(file_path)
    #     raise HTTPException(status_code=400, detail="File failed security scan")
    
    # Process the document and extract events
    try:
        events = process_document(file_path, confidence_threshold)
        
        # Schedule file deletion after processing
        background_tasks.add_task(os.remove, file_path)
        
        return EventResponse(
            filename=original_filename,
            events=events,
            processed_at=datetime.now().isoformat(),
            event_count=len(events)
        )
    except Exception as e:
        # Clean up file in case of error
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=500, detail=f"Error processing document: {str(e)}")


@app.post("/upload/batch/", response_model=List[EventResponse])
async def upload_batch(
    background_tasks: BackgroundTasks,
    files: List[UploadFile] = File(...),
    confidence_threshold: float = Form(0.7)
):
    if len(files) > 10:
        raise HTTPException(status_code=400, detail="Maximum 10 files can be uploaded at once")
    
    results = []
    
    for file in files:
        # Validate file format
        if not validate_file(file):
            results.append(EventResponse(
                filename=file.filename,
                events=[],
                processed_at=datetime.now().isoformat(),
                event_count=0,
                error="Invalid file format. Only PDF and DOCX are supported."
            ))
            continue
        
        # Generate a unique filename
        original_filename = file.filename
        safe_filename = sanitize_filename(original_filename)
        unique_filename = f"{uuid.uuid4()}_{safe_filename}"
        file_path = os.path.join(UPLOAD_DIR, unique_filename)
        
        try:
            # Save the uploaded file
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            
            # Process the document and extract events
            events = process_document(file_path, confidence_threshold)
            
            # Schedule file deletion after processing
            background_tasks.add_task(os.remove, file_path)
            
            results.append(EventResponse(
                filename=original_filename,
                events=events,
                processed_at=datetime.now().isoformat(),
                event_count=len(events)
            ))
        except Exception as e:
            # Clean up file in case of error
            if os.path.exists(file_path):
                os.remove(file_path)
            
            results.append(EventResponse(
                filename=original_filename,
                events=[],
                processed_at=datetime.now().isoformat(),
                event_count=0,
                error=str(e)
            ))
    
    return results


@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)