from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from app.db.session import get_db
from app.db.models import Job
import pydantic
from datetime import datetime
from uuid import UUID

router = APIRouter(prefix="/jobs", tags=["Jobs"])

class JobRead(pydantic.BaseModel):
    id: UUID
    role: str
    company_name: str
    location: str
    match_score: float
    apply_link: str
    posting_date: datetime

    class Config:
        from_attributes = True

@router.get("/", response_model=List[JobRead])
async def list_jobs(
    db: AsyncSession = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    min_score: float = 0.0
):
    query = select(Job).filter(Job.match_score >= min_score).offset(skip).limit(limit)
    result = await db.execute(query)
    # Note: Simplified join for company name would be needed in production models
    return result.scalars().all()

@router.get("/{job_id}", response_model=JobRead)
async def get_job(job_id: UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Job).filter(Job.id == job_id))
    job = result.scalar_one_or_none()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job
