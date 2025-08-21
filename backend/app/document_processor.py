import os
import pdfplumber
import fitz  # PyMuPDF
import docx
import pytesseract
from PIL import Image
import spacy
import nltk
from transformers import pipeline
import pandas as pd
import numpy as np
from typing import List, Dict, Any, Tuple, Optional
import re
import tempfile

# Import local modules
from app.models.event import Event
from app.utils.text_processor import clean_text, extract_dates

# Initialize NLP components
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    # Download the model if not available
    spacy.cli.download("en_core_web_sm")
    nlp = spacy.load("en_core_web_sm")

# Download necessary NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('averaged_perceptron_tagger')
except LookupError:
    nltk.download('averaged_perceptron_tagger')

# Event types and related keywords
EVENT_TYPES = {
    "arrival": ["arrived", "arrival", "anchored", "berthed", "alongside", "entered port"],
    "departure": ["departed", "departure", "sailed", "left", "cast off", "unberthed"],
    "loading": ["loading", "commenced loading", "cargo operations", "loading operations", "loading started"],
    "discharge": ["discharge", "discharging", "unloading", "commenced discharge", "discharge operations"],
    "waiting": ["waiting", "waiting for", "standby", "standing by", "awaiting"],
    "pilot": ["pilot", "pilot on board", "pilot embarked", "pilot disembarked"],
    "survey": ["survey", "inspection", "surveyor", "inspector", "inspected"],
    "bunkering": ["bunker", "bunkering", "fuel", "refueling", "taking bunkers"],
    "shifting": ["shifting", "shifted", "moved", "repositioned", "change of berth"],
    "anchorage": ["anchor", "anchored", "at anchorage", "dropped anchor", "weighed anchor"]
}


def extract_text_from_pdf(file_path: str) -> str:
    """Extract text from PDF using pdfplumber and PyMuPDF, with OCR fallback."""
    text = ""
    
    # Try PyMuPDF first
    try:
        doc = fitz.open(file_path)
        for page in doc:
            text += page.get_text()
        doc.close()
        
        # If we got reasonable text, return it
        if len(text.strip()) > 100:
            return text
    except Exception as e:
        print(f"PyMuPDF extraction failed: {e}")
    
    # Try pdfplumber as backup
    try:
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text() or ""
                text += page_text + "\n"
                
        # If we got reasonable text, return it
        if len(text.strip()) > 100:
            return text
    except Exception as e:
        print(f"pdfplumber extraction failed: {e}")
    
    # If both methods failed or returned minimal text, try OCR
    if len(text.strip()) < 100:
        try:
            text = ""
            doc = fitz.open(file_path)
            for page_num, page in enumerate(doc):
                # Get the page as a pixmap and save as temporary image
                pix = page.get_pixmap()
                with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as temp_file:
                    pix.save(temp_file.name)
                    # Use Tesseract OCR to extract text from the image
                    image = Image.open(temp_file.name)
                    page_text = pytesseract.image_to_string(image)
                    text += page_text + "\n"
                    # Clean up temp file
                    temp_file.close()
                    os.unlink(temp_file.name)
            doc.close()
        except Exception as e:
            print(f"OCR extraction failed: {e}")
    
    return text


def extract_text_from_docx(file_path: str) -> str:
    """Extract text from Word document."""
    try:
        doc = docx.Document(file_path)
        text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
        return text
    except Exception as e:
        print(f"DOCX extraction failed: {e}")
        return ""


def identify_events(text: str, confidence_threshold: float = 0.7) -> List[Event]:
    """Identify port operation events and their timestamps from text."""
    # Clean and preprocess text
    cleaned_text = clean_text(text)
    
    # Split text into paragraphs/sentences for processing
    paragraphs = [p for p in cleaned_text.split('\n') if p.strip()]
    sentences = nltk.sent_tokenize(cleaned_text)
    
    events = []
    
    # Process each paragraph to find potential events
    for paragraph in paragraphs:
        # Skip very short paragraphs
        if len(paragraph.split()) < 3:
            continue
        
        # Process with spaCy for entity recognition
        doc = nlp(paragraph)
        
        # Extract dates and times from the paragraph
        dates = extract_dates(paragraph)
        
        # If no dates found, skip this paragraph
        if not dates:
            continue
        
        # Look for event keywords in the paragraph
        event_found = False
        for event_type, keywords in EVENT_TYPES.items():
            confidence = 0.0
            matched_keyword = None
            
            # Check for keyword matches
            for keyword in keywords:
                if keyword.lower() in paragraph.lower():
                    matched_keyword = keyword
                    # Simple confidence based on keyword presence and proximity to dates
                    confidence = 0.7
                    
                    # Increase confidence if keyword is near a date
                    for date in dates:
                        date_pos = paragraph.lower().find(date['text'].lower())
                        keyword_pos = paragraph.lower().find(keyword.lower())
                        if abs(date_pos - keyword_pos) < 50:  # If within 50 chars
                            confidence += 0.1
                    
                    # Cap confidence at 1.0
                    confidence = min(confidence, 1.0)
                    break
            
            # If confidence meets threshold, create an event
            if confidence >= confidence_threshold and matched_keyword:
                event_found = True
                
                # Determine start and end times from available dates
                start_time = None
                end_time = None
                
                if len(dates) >= 2:
                    # If we have at least two dates, use them as start and end
                    start_time = dates[0]['datetime']
                    end_time = dates[1]['datetime']
                elif len(dates) == 1:
                    # If only one date, use it as start time
                    start_time = dates[0]['datetime']
                
                # Create event object
                event = Event(
                    event_type=event_type,
                    description=paragraph[:200],  # Limit description length
                    start_time=start_time.isoformat() if start_time else None,
                    end_time=end_time.isoformat() if end_time else None,
                    confidence=confidence,
                    needs_review=(confidence < 0.9 or end_time is None)
                )
                
                events.append(event)
    
    return events


def process_document(file_path: str, confidence_threshold: float = 0.7) -> List[Event]:
    """Process a document and extract events."""
    # Extract text based on file type
    file_ext = os.path.splitext(file_path)[1].lower()
    
    if file_ext == ".pdf":
        text = extract_text_from_pdf(file_path)
    elif file_ext in [".docx", ".doc"]:
        text = extract_text_from_docx(file_path)
    else:
        raise ValueError(f"Unsupported file format: {file_ext}")
    
    # Identify events in the text
    events = identify_events(text, confidence_threshold)
    
    return events