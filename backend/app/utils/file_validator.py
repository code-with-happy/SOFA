from fastapi import UploadFile
import os
import magic
from typing import List, Set

# Allowed file extensions
ALLOWED_EXTENSIONS = {".pdf", ".docx", ".doc"}

# Allowed MIME types
ALLOWED_MIME_TYPES = {
    "application/pdf",  # PDF
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",  # DOCX
    "application/msword"  # DOC
}


def validate_file(file: UploadFile) -> bool:
    """Validate file format and extension."""
    # Check file extension
    _, file_ext = os.path.splitext(file.filename)
    if file_ext.lower() not in ALLOWED_EXTENSIONS:
        return False
    
    # Check file content type (basic check)
    if file.content_type not in ALLOWED_MIME_TYPES:
        return False
    
    # For more thorough validation, we would check the file's magic bytes
    # This requires reading the file content, which we'll skip for now
    # as it would require buffering the file
    
    return True


def validate_file_size(file: UploadFile, max_size_mb: int = 10) -> bool:
    """Validate file size."""
    # Convert max size to bytes
    max_size_bytes = max_size_mb * 1024 * 1024
    
    # Get file size
    file.file.seek(0, os.SEEK_END)
    file_size = file.file.tell()
    file.file.seek(0)  # Reset file position
    
    return file_size <= max_size_bytes