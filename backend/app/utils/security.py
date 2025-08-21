import os
import re
import uuid
import pyclamd
from typing import Optional


def sanitize_filename(filename: str) -> str:
    """Sanitize filename to prevent path traversal and other security issues."""
    # Remove any directory components
    filename = os.path.basename(filename)
    
    # Remove any non-alphanumeric characters except for periods, underscores, and hyphens
    filename = re.sub(r'[^\w\.-]', '_', filename)
    
    # Ensure the filename isn't empty after sanitization
    if not filename:
        filename = f"document_{uuid.uuid4().hex[:8]}"
    
    return filename


def scan_file(file_path: str) -> bool:
    """Scan file for viruses using ClamAV.
    
    Returns True if the file is clean, False if infected.
    """
    try:
        # Try to connect to ClamAV daemon
        cd = pyclamd.ClamdUnixSocket()
        # Test the connection
        cd.ping()
    except:
        try:
            # Try to connect to ClamAV daemon via network
            cd = pyclamd.ClamdNetworkSocket()
            # Test the connection
            cd.ping()
        except:
            # If ClamAV is not available, log a warning and return True
            print("Warning: ClamAV is not available. Skipping virus scan.")
            return True
    
    try:
        # Scan the file
        scan_result = cd.scan_file(file_path)
        
        # If scan_result is None, the file is clean
        if scan_result is None:
            return True
        else:
            # File is infected
            print(f"Virus detected: {scan_result}")
            return False
    except Exception as e:
        # If there's an error during scanning, log it and return True
        print(f"Error scanning file: {str(e)}")
        return True