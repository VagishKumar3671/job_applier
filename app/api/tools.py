from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from app.services.generator import ResumeGeneratorService
from app.db.session import get_db
from app.db.models import Job, UserPreferences
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID

router = APIRouter(prefix="/tools", tags=["AI Tools"])

class GenerationRequest(BaseModel):
    job_id: UUID

@router.post("/generate-cl")
async def generate_cl(request: GenerationRequest, db: AsyncSession = Depends(get_db)):
    # 1. Fetch Job
    job_result = await db.execute(select(Job).filter(Job.id == request.job_id))
    job = job_result.scalar_one_or_none()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
        
    # 2. Fetch User Prefs (for resume_text)
    pref_result = await db.execute(select(UserPreferences))
    prefs = pref_result.scalars().first()
    if not prefs or not prefs.resume_text:
        raise HTTPException(status_code=400, detail="User resume not found. Please upload it in preferences.")

    cl = await ResumeGeneratorService.generate_cover_letter(
        resume_text=prefs.resume_text,
        job_description=job.description,
        company_name="Company", # Should be joined from company_id
        role=job.role
    )
    return {"cover_letter": cl}
