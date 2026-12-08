# TalentVerify

Web application and n8n workflow for parsing uploaded CVs (PDF/DOCX), storing candidate records in MySQL, and verifying details against LinkedIn profiles.

## Features

- **CV Parsing (`backend/cv_parser.py`)**: Extracts candidate name, email, phone, LinkedIn URL (including hyperlinks embedded in PDF annotations), education, experience, and skills from PDF and DOCX files.
- **Database Storage (`database/db_connection.py`)**: Stores candidate details and match results in MySQL (`candidates` table), with automatic SQLite fallback if MySQL is unavailable.
- **LinkedIn Verification (`backend/linkedin_service.py`, `backend/matcher.py`)**: Fetches public LinkedIn profile metadata and scores alignment across name, experience, education, and skills to assign `'Matched with LinkedIn profile'` or `'LinkedIn profile doesn\'t match'`.
- **n8n Integration (`n8n_cv_matcher_workflow.json`)**: 7-node workflow connecting a webhook trigger, FastAPI endpoints, MySQL inserts/updates, cross-checking logic, and webhook response.
- **Web UI (`frontend/`)**: Drag-and-drop upload form, step status display, verification summary, and searchable candidate table.

## Workflow Flow

1. User uploads a PDF or DOCX resume from the web portal (or triggers the n8n webhook).
2. `cv_parser.py` extracts candidate entities from text and PDF annotations.
3. The record is inserted into MySQL (`candidates` table) with `match_status = 'Pending'`.
4. `linkedin_service.py` retrieves public profile metadata for the extracted LinkedIn URL.
5. `matcher.py` computes a 100-point verification score:
   - Name similarity: 45 pts (`SequenceMatcher`, minimum 70% required)
   - Experience overlap: 25 pts
   - Education overlap: 15 pts
   - Skills overlap: 15 pts
6. If the name matches and score >= 60, `match_status` is updated to `'Matched with LinkedIn profile'`; otherwise `'LinkedIn profile doesn\'t match'`.

## Database Schema

Database: `cv_verifier_db`, Table: `candidates` (see [`database/schema.sql`](database/schema.sql)):

```sql
CREATE TABLE IF NOT EXISTS candidates (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) DEFAULT NULL,
    phone VARCHAR(50) DEFAULT NULL,
    linkedin_url VARCHAR(500) DEFAULT NULL,
    educational_background TEXT DEFAULT NULL,
    professional_background TEXT DEFAULT NULL,
    experiences TEXT DEFAULT NULL,
    skills TEXT DEFAULT NULL,
    raw_cv_text MEDIUMTEXT DEFAULT NULL,
    linkedin_scraped_data JSON DEFAULT NULL,
    match_status VARCHAR(100) NOT NULL DEFAULT 'Pending',
    match_score INT DEFAULT 0,
    match_reason TEXT DEFAULT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);
```

## Tech Stack

- **Backend**: Python, FastAPI, Uvicorn, pypdf, python-docx, BeautifulSoup4
- **Database**: MySQL (PyMySQL), SQLite fallback
- **Automation**: n8n
- **Frontend**: HTML, CSS, Vanilla JavaScript
- **Deployment**: Docker, Docker Compose, Render

## Local Setup

1. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```

2. Configure environment variables if needed (copy `.env.example` to `.env`):
   - `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_DATABASE`

3. Start MySQL (port `3306`) and initialize the table:
   ```powershell
   python database/db_connection.py
   ```

4. Run the FastAPI server:
   ```powershell
   python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
   ```

5. Open `http://127.0.0.1:8000/` in your browser.

## Tests & Utilities

- Run integration tests:
  ```powershell
  python backend/test_cv_matcher.py
  ```
- Print database records:
  ```powershell
  python database/show_candidates.py
  ```

## n8n Workflow

Import [`n8n_cv_matcher_workflow.json`](n8n_cv_matcher_workflow.json) into n8n to view or run the 7-node pipeline:
`CV Upload Webhook` -> `Extract CV Information` -> `Save Candidate to MySQL (Pending)` -> `Scrape LinkedIn Profile` -> `Cross Check CV vs LinkedIn` -> `Update MySQL Match Status` -> `Respond to Webhook`.
