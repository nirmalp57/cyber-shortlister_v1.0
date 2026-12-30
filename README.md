<p align="center"> <img src="assets/banner.png" alt="Cyber-Shortlister Banner" width="100%" /> </p>

<h1 align="center">Cyber-Shortlister v1.0</h1>

<p align="center"> <strong>Local Offline Cybersecurity CV Screener</strong> </p>

<p align="center"> <img src="https://img.shields.io/badge/Mode-100%25%20Offline-2ea44f?style=for-the-badge" alt="100% Offline" /> <img src="https://img.shields.io/badge/Backend-FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI" /> <img src="https://img.shields.io/badge/Frontend-HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white" alt="HTML5" /> <img src="https://img.shields.io/badge/Input-.pdf%20%7C%20.docx-1f6feb?style=for-the-badge" alt="PDF and DOCX" /> <img src="https://img.shields.io/badge/Export-Excel-217346?style=for-the-badge&logo=microsoftexcel&logoColor=white" alt="Excel Export" /> </p>

---

## Overview

A fast, 100% offline **FastAPI + HTML5** tool built to shortlist cybersecurity resumes (`VAPT Intern`, `VAPT Analyst`, `GRC Intern`, `Red Teamer`) with strict skill gatekeepers, hands-on context verification, and custom single-cell Excel export.

### Why It Stands Out

| Feature | What It Does |
| :--- | :--- |
| **100% Offline & Local** | Runs entirely on your machine (`127.0.0.1:8000`) — no external APIs or cloud uploads required. |
| **Role-Focused Screening** | Tailored for **VAPT Intern**, **VAPT Analyst**, **GRC Intern**, and **Red Teamer** resumes. |
| **Strict Skill Gatekeepers** | Filters candidates against essential role requirements before ranking. |
| **Hands-On Context Verification** | Goes beyond simple keyword matching to check practical experience context. |
| **Bulk Folder Upload** | Accepts an entire folder of `.pdf` and `.docx` resumes in one click. |
| **Custom Single-Cell Excel Export** | Produces clean, ready-to-review spreadsheets for hiring workflows. |

---

## Interface Preview

<p align="center"> <img src="assets/interface.png" alt="Cyber-Shortlister Interface" width="100%" /> </p>

---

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

Support This Project

<p align="center"> If Cyber-Shortlister saves you time during hiring, consider buying me a coffee! ☕ </p>

<p align="center"> <a href="https://www.buymeacoffee.com/YOUR_USERNAME" target="_blank"> <img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me A Coffee" height="45" /> </a> </p>
