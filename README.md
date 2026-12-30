# Cyber-Shortlister v1.0 (Local Offline Cybersecurity CV Screener)

A fast, 100% offline FastAPI + HTML5 tool built to shortlist cybersecurity resumes (`VAPT Intern`, `VAPT Analyst`, `GRC Intern`, `Red Teamer`) with strict skill gatekeepers, hands-on context verification, and custom single-cell Excel export.

## Quick Setup & Run

1. Open your terminal inside the `cyber-shortlister` folder.
2. Create and activate a Python virtual environment:
   ```bash
   python -m venv venv
   venv\Scripts\activate        # Windows
   # source venv/bin/activate     # macOS / Linux
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Launch the local server:
   ```bash
   uvicorn app:app --reload --port 8000
   ```
5. Open `http://127.0.0.1:8000` in your browser, click **Upload CV Folder**, and select your folder of `.pdf` / `.docx` resumes.
