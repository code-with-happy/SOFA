import re
import dateutil.parser
from typing import List, Dict, Any, Optional
from datetime import datetime

# Regular expressions for date and time patterns
DATE_PATTERNS = [
    # Common date formats
    r'\b(\d{1,2})[-/\.](\d{1,2})[-/\.](\d{2,4})\b',  # DD/MM/YYYY or MM/DD/YYYY
    r'\b(\d{2,4})[-/\.](\d{1,2})[-/\.](\d{1,2})\b',  # YYYY/MM/DD
    
    # Written dates
    r'\b(\d{1,2})(?:st|nd|rd|th)? (Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?) (\d{2,4})\b',
    r'\b(Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?) (\d{1,2})(?:st|nd|rd|th)?, (\d{2,4})\b',
    
    # ISO format
    r'\b(\d{4})-(\d{2})-(\d{2})\b',
]

# Time patterns
TIME_PATTERNS = [
    r'\b(\d{1,2}):(\d{2})(?::(\d{2}))? ?(AM|PM|am|pm)?\b',  # 12:34 or 12:34:56 or 12:34 PM
    r'\b(\d{1,2})\.(\d{2})(?:\.(\d{2}))? ?(AM|PM|am|pm)?\b',  # 12.34 or 12.34.56 or 12.34 PM
    r'\b(\d{1,2}) ?h(?:ours)? ?(\d{2})?\b',  # 12h or 12h30 or 12 hours 30
]

# Combined date-time patterns
DATETIME_PATTERNS = [
    # Date followed by time
    r'\b(\d{1,2})[-/\.](\d{1,2})[-/\.](\d{2,4}) (\d{1,2}):(\d{2})(?::(\d{2}))? ?(AM|PM|am|pm)?\b',
    r'\b(\d{2,4})[-/\.](\d{1,2})[-/\.](\d{1,2}) (\d{1,2}):(\d{2})(?::(\d{2}))? ?(AM|PM|am|pm)?\b',
    
    # Written date with time
    r'\b(\d{1,2})(?:st|nd|rd|th)? (Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?) (\d{2,4}) (\d{1,2}):(\d{2})(?::(\d{2}))? ?(AM|PM|am|pm)?\b',
    r'\b(Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?) (\d{1,2})(?:st|nd|rd|th)?, (\d{2,4}) (\d{1,2}):(\d{2})(?::(\d{2}))? ?(AM|PM|am|pm)?\b',
]


def clean_text(text: str) -> str:
    """Clean and normalize text for processing."""
    # Replace multiple spaces with a single space
    text = re.sub(r'\s+', ' ', text)
    
    # Replace common OCR errors
    text = text.replace('l', '1').replace('O', '0')
    
    # Normalize newlines
    text = text.replace('\r\n', '\n').replace('\r', '\n')
    
    return text


def extract_dates(text: str) -> List[Dict[str, Any]]:
    """Extract dates and times from text."""
    results = []
    
    # First, look for combined date-time patterns
    for pattern in DATETIME_PATTERNS:
        matches = re.finditer(pattern, text)
        for match in matches:
            try:
                # Extract the full matched text
                date_text = match.group(0)
                # Parse with dateutil for flexibility
                dt = dateutil.parser.parse(date_text, fuzzy=True)
                results.append({
                    'text': date_text,
                    'datetime': dt,
                    'has_time': True
                })
            except (ValueError, OverflowError):
                continue
    
    # Then look for separate date patterns
    for pattern in DATE_PATTERNS:
        matches = re.finditer(pattern, text)
        for match in matches:
            try:
                # Extract the full matched text
                date_text = match.group(0)
                # Check if this date is already part of a datetime we found
                already_included = False
                for result in results:
                    if date_text in result['text']:
                        already_included = True
                        break
                
                if not already_included:
                    # Parse with dateutil for flexibility
                    dt = dateutil.parser.parse(date_text, fuzzy=True)
                    # Set time to noon if no time specified
                    if dt.hour == 0 and dt.minute == 0 and dt.second == 0:
                        dt = dt.replace(hour=12)
                    
                    results.append({
                        'text': date_text,
                        'datetime': dt,
                        'has_time': False
                    })
            except (ValueError, OverflowError):
                continue
    
    # Finally, look for time patterns that might be associated with dates
    for pattern in TIME_PATTERNS:
        matches = re.finditer(pattern, text)
        for match in matches:
            try:
                time_text = match.group(0)
                
                # Look for nearby dates (within 50 characters)
                for i, result in enumerate(results):
                    if not result['has_time']:
                        date_pos = text.find(result['text'])
                        time_pos = match.start()
                        
                        if abs(date_pos - time_pos) < 50:
                            # Parse the time
                            time_dt = dateutil.parser.parse(time_text, fuzzy=True)
                            
                            # Update the existing date with this time
                            updated_dt = result['datetime'].replace(
                                hour=time_dt.hour,
                                minute=time_dt.minute,
                                second=time_dt.second
                            )
                            
                            # Update the result
                            results[i] = {
                                'text': f"{result['text']} {time_text}",
                                'datetime': updated_dt,
                                'has_time': True
                            }
                            break
            except (ValueError, OverflowError):
                continue
    
    # Sort results by the datetime
    results.sort(key=lambda x: x['datetime'])
    
    return results