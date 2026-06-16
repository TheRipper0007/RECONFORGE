from fastapi import FastAPI, Depends, BackgroundTasks, HTTPException, Request
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from typing import Dict, Any
import os

from .database import get_db, engine
from .models import Base, ScanTask, Subdomain, Vulnerability
from .scanner.orchestrator import run_full_scan

app = FastAPI(title="ReconForge", description="Bug Bounty Automation Framework")

# Mount screenshots directory for web access
os.makedirs("/app/screenshots", exist_ok=True)
app.mount("/screenshots", StaticFiles(directory="/app/screenshots"), name="screenshots")

templates = Jinja2Templates(directory="reconforge/templates")

@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

class ScanRequest(BaseModel):
    domain: str

@app.post("/api/scans", response_model=Dict[str, Any])
async def start_scan(scan_req: ScanRequest, background_tasks: BackgroundTasks, db: AsyncSession = Depends(get_db)):
    new_task = ScanTask(target_domain=scan_req.domain, status="pending")
    db.add(new_task)
    await db.commit()
    await db.refresh(new_task)

    background_tasks.add_task(run_full_scan, new_task.id, scan_req.domain, db)
    return {"scan_id": new_task.id, "status": "pending"}

@app.get("/api/scans/{scan_id}")
async def get_scan_status(scan_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(ScanTask).where(ScanTask.id == scan_id))
    task = result.scalar_one_or_none()
    if not task:
        raise HTTPException(status_code=404, detail="Scan not found")
    return {
        "id": task.id,
        "target": task.target_domain,
        "status": task.status,
        "created_at": task.created_at.isoformat() if task.created_at else None,
        "completed_at": task.completed_at.isoformat() if task.completed_at else None,
        "error": task.error_message,
        "results": task.results or {}
    }

@app.get("/api/scans/{scan_id}/results")
async def get_scan_results(scan_id: int, db: AsyncSession = Depends(get_db)):
    sub_res = await db.execute(select(Subdomain).where(Subdomain.scan_id == scan_id))
    vuln_res = await db.execute(select(Vulnerability).where(Vulnerability.scan_id == scan_id))
    subdomains = sub_res.scalars().all()
    vulns = vuln_res.scalars().all()
    return {
        "subdomains": [{"subdomain": s.subdomain, "alive": s.is_alive, "status_code": s.status_code, "title": s.title} for s in subdomains],
        "vulnerabilities": [{"url": v.url, "name": v.name, "severity": v.severity, "description": v.description} for v in vulns]
    }

@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(ScanTask).order_by(ScanTask.created_at.desc()))
    scans = result.scalars().all()
    return templates.TemplateResponse("index.html", {"request": request, "scans": scans})

@app.get("/reports/{scan_id}/html", response_class=HTMLResponse)
async def get_html_report(scan_id: int, db: AsyncSession = Depends(get_db)):
    from .reporting.html_report import generate_html_report
    html = await generate_html_report(scan_id, db)
    return HTMLResponse(content=html)

@app.get("/reports/{scan_id}/pdf")
async def get_pdf_report(scan_id: int, db: AsyncSession = Depends(get_db)):
    from .reporting.pdf_report import generate_pdf_report
    pdf_path = await generate_pdf_report(scan_id, db)
    return FileResponse(pdf_path, media_type="application/pdf", filename=f"reconforge_scan_{scan_id}.pdf")

@app.get("/reports/{scan_id}/csv")
async def get_csv_report(scan_id: int, db: AsyncSession = Depends(get_db)):
    from .reporting.csv_export import export_to_csv
    csv_path = await export_to_csv(scan_id, db)
    return FileResponse(csv_path, media_type="text/csv", filename=f"reconforge_scan_{scan_id}.csv")