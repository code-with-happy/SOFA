from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class Event(BaseModel):
    """Model for a port operation event."""
    event_type: str = Field(..., description="Type of event (e.g., arrival, departure, loading)")
    description: str = Field(..., description="Description of the event")
    start_time: Optional[str] = Field(None, description="Start time of the event in ISO format")
    end_time: Optional[str] = Field(None, description="End time of the event in ISO format")
    confidence: float = Field(..., description="Confidence score of the extraction (0.0-1.0)")
    needs_review: bool = Field(False, description="Flag indicating if the event needs manual review")


class EventResponse(BaseModel):
    """Response model for document processing."""
    filename: str = Field(..., description="Original filename of the processed document")
    events: List[Event] = Field(default_factory=list, description="List of extracted events")
    processed_at: str = Field(..., description="Timestamp when the document was processed")
    event_count: int = Field(..., description="Number of events extracted")
    error: Optional[str] = Field(None, description="Error message, if any")