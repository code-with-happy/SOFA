# SoF Event Extractor

A free and open-source web application that processes Statement of Facts (SoF) documents and extracts port operation events with their start and end times.

## Features

- Document Upload: Support for PDF and Word files with drag-and-drop functionality
- Event Extraction: Identifies port operation events and their timestamps from SoF documents
- Validation & Error Handling: Ensures completeness of extracted data and highlights ambiguous results
- Output & Download: Displays results in a structured table with filtering options and export to CSV/JSON
- User-friendly Interface: Responsive design with real-time processing status

## Technical Stack

- Frontend: React + TailwindCSS
- Backend: Python with FastAPI
- OCR: Tesseract (open-source)
- NLP: spaCy, NLTK, Hugging Face free models
- Data Handling: Pandas, NumPy, SQLite
- Security: ClamAV for virus scanning, file sanitization

## Project Structure

```
sof-event-extractor/
├── frontend/            # React + TailwindCSS frontend
└── backend/             # Python FastAPI backend
    ├── app/             # Application code
    ├── models/          # NLP models and data processing
    └── tests/           # Backend tests
```

## Getting Started

### Prerequisites

- Node.js and npm
- Python 3.8+
- Tesseract OCR

### Installation

1. Clone the repository
2. Set up the backend:
   ```
   cd backend
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. Set up the frontend:
   ```
   cd frontend
   npm install
   ```

### Running the Application

1. Start the backend server:
   ```
   cd backend
   uvicorn app.main:app --reload
   ```
2. Start the frontend development server:
   ```
   cd frontend
   npm start
   ```

## License

This project is licensed under the MIT License - see the LICENSE file for details.