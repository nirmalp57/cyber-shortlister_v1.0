import json
import shutil
from pathlib import Path
from typing import List, Optional
from concurrent.futures import ProcessPoolExecutor

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from engine.parser import parse_resume
from engine.scorer import score_candidate
from engine.history import check_and_save, history_report, ARCHIVE_DIR
from engine.exporter import export_excel_report, copy_shortlisted_files, format_single_cell_profile

BASE_DIR = Path(__file__).resolve().parent
UPLOADS_DIR = BASE_DIR / "uploads"
OUTPUT_DIR = BASE_DIR / "output"
STATIC_DIR = BASE_DIR / "static"
ROLES_FILE = BASE_DIR / "roles_config.json"

UPLOADS_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

app = FastAPI(title="Cyber-Shortlister v1.0 (Local Offline)")
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

# In-memory session store for the active batch
SESSION_STATE = {
    "role": "VAPT Analyst",
    "cutoff": 75,
    "parsed_cvs": [],
    "results": []
}


def load_roles() -> dict:
    with open(ROLES_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def _parse_single_file(file_path_str: str) -> dict:
    try:
        return parse_resume(Path(file_path_str))
    except Exception:  # one damaged file must not abort a bulk batch
        path = Path(file_path_str)
        fields = dict.fromkeys(["Contact", "skills_raw", "labs"], "")
        fields["Name"] = path.stem
        return {"filename": path.name, "filepath": file_path_str, "raw_text": "",
                "sections": {}, "links": [], "profile_fields": fields}


@app.get("/", response_class=HTMLResponse)
async def serve_dashboard():
    index_file = STATIC_DIR / "index.html"
    return index_file.read_text(encoding="utf-8")


@app.get("/api/roles")
async def get_roles():
    return load_roles()


@app.post("/api/screen")
async def screen_resumes(
    files: List[UploadFile] = File(...),
    role: str = Form("VAPT Analyst"),
    cutoff: int = Form(75),
    gatekeepers: Optional[str] = Form(None),
    min_exp: int = Form(6)
):
    roles = load_roles()
    if role not in roles:
        raise HTTPException(status_code=400, detail=f"Unknown role: {role}")

    # Clear previous upload batch cleanly
    for existing in UPLOADS_DIR.iterdir():
        if existing.is_file():
            existing.unlink()

    saved_paths: List[Path] = []
    for upload in files:
        # Handle folder upload filenames like "CV_Folder/John_Doe.pdf"
        clean_name = Path(upload.filename).name
        if not clean_name or clean_name.startswith("."):
            continue
        if Path(clean_name).suffix.lower() not in {".pdf", ".docx"}:
            continue

        dest = UPLOADS_DIR / clean_name
        # Avoid overwrite if two subfolders have identical filename
        counter = 1
        while dest.exists():
            dest = UPLOADS_DIR / f"{Path(clean_name).stem}_{counter}{Path(clean_name).suffix}"
            counter += 1

        with open(dest, "wb") as buffer:
            shutil.copyfileobj(upload.file, buffer)
        saved_paths.append(dest)

    if not saved_paths:
        raise HTTPException(status_code=400, detail="No valid .pdf or .docx resumes found in the selected folder/files.")

    # Parse all CVs in parallel across CPU cores
    parsed_cvs = []
    if len(saved_paths) > 1:
        with ProcessPoolExecutor() as pool:
            parsed_cvs = list(pool.map(_parse_single_file, [str(p) for p in saved_paths]))
    else:
        parsed_cvs = [_parse_single_file(str(saved_paths[0]))]

    check_and_save(parsed_cvs, roles)

    enabled_gk = json.loads(gatekeepers) if gatekeepers else None
    role_cfg = roles[role]

    results = [
        score_candidate(cv, role, role_cfg, cutoff_score=cutoff, enabled_gatekeepers=enabled_gk, min_experience=min_exp)
        for cv in parsed_cvs
    ]
    results.sort(key=lambda x: x["score"], reverse=True)

    for idx, r in enumerate(results, start=1):
        r["rank"] = idx
        r["single_cell_preview"] = format_single_cell_profile(r["profile_fields"])
        r["history"] = next(c["history"] for c in parsed_cvs if c["filename"] == r["filename"])
        r["history_report"] = history_report(r["history"])

    SESSION_STATE["role"] = role
    SESSION_STATE["cutoff"] = cutoff
    SESSION_STATE["parsed_cvs"] = parsed_cvs
    SESSION_STATE["results"] = results

    return {"total": len(results), "results": results}


class RescoreRequest(BaseModel):
    role: str
    cutoff: int
    gatekeepers: Optional[List[str]] = None
    min_exp: int = 6


@app.post("/api/rescore")
async def rescore_batch(req: RescoreRequest):
    roles = load_roles()
    if req.role not in roles:
        raise HTTPException(status_code=400, detail=f"Unknown role: {req.role}")

    if not SESSION_STATE["parsed_cvs"]:
        return {"total": 0, "results": []}

    role_cfg = roles[req.role]
    results = [
        score_candidate(cv, req.role, role_cfg, cutoff_score=req.cutoff, enabled_gatekeepers=req.gatekeepers, min_experience=req.min_exp)
        for cv in SESSION_STATE["parsed_cvs"]
    ]
    results.sort(key=lambda x: x["score"], reverse=True)

    for idx, r in enumerate(results, start=1):
        r["rank"] = idx
        r["single_cell_preview"] = format_single_cell_profile(r["profile_fields"])
        r["history"] = next(c["history"] for c in SESSION_STATE["parsed_cvs"] if c["filename"] == r["filename"])
        r["history_report"] = history_report(r["history"])

    SESSION_STATE["role"] = req.role
    SESSION_STATE["cutoff"] = req.cutoff
    SESSION_STATE["results"] = results

    return {"total": len(results), "results": results}


class OverrideRequest(BaseModel):
    filename: str
    new_decision: str  # SHORTLISTED or REJECTED


@app.post("/api/override")
async def override_decision(req: OverrideRequest):
    for item in SESSION_STATE["results"]:
        if item["filename"] == req.filename:
            item["decision"] = req.new_decision
            if req.new_decision == "REJECTED":
                item["track"] = "NONE"
            elif item["track"] == "NONE":
                item["track"] = "INTERN" if "intern" in item["role"].lower() else "FULL-TIME"
            note = f"\n[HR MANUAL OVERRIDE]: Status manually set to {req.new_decision}."
            if "[HR MANUAL OVERRIDE]" not in item["detailed_comment"]:
                item["detailed_comment"] += note
            item["short_reason"] = f"Manual HR Override -> {req.new_decision} | " + item["short_reason"]
            return {"status": "ok", "results": SESSION_STATE["results"]}
    raise HTTPException(status_code=404, detail="Candidate not found")


@app.get("/api/export/excel")
async def download_excel(only_shortlisted: bool = False):
    if not SESSION_STATE["results"]:
        raise HTTPException(status_code=400, detail="No resumes screened yet.")

    safe_role = "".join(c if c.isalnum() else "_" for c in SESSION_STATE["role"]).strip("_")
    suffix = "Shortlisted_Only" if only_shortlisted else "Full_Audit"
    excel_path = OUTPUT_DIR / f"CyberShortlist_{safe_role}_{suffix}.xlsx"

    export_excel_report(SESSION_STATE["results"], excel_path, only_shortlisted=only_shortlisted)
    return FileResponse(
        path=str(excel_path),
        filename=excel_path.name,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )


@app.post("/api/export/folder")
async def export_shortlisted_folder():
    if not SESSION_STATE["results"]:
        raise HTTPException(status_code=400, detail="No resumes screened yet.")
    info = copy_shortlisted_files(SESSION_STATE["results"], SESSION_STATE["role"], OUTPUT_DIR)
    return info


@app.get("/api/cv/{filename}")
async def view_original_cv(filename: str):
    target = UPLOADS_DIR / Path(filename).name
    if not target.exists():
        raise HTTPException(status_code=404, detail="CV file not found")
    return FileResponse(path=str(target), filename=target.name)


@app.get("/api/history/file/{digest}")
async def view_previous_cv(digest: str):
    match = next((p for p in ARCHIVE_DIR.glob("*") if p.stem == digest), None)
    if not match:
        raise HTTPException(status_code=404, detail="Previous CV not found")
    return FileResponse(path=str(match), filename=f"previous_version{match.suffix}")
