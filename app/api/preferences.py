from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from app.db.session import get_db
from app.db.models import UserPreferences
from typing import List, Optional
import pydantic
from uuid import UUID

router = APIRouter(prefix="/preferences", tags=["Preferences"])

class PreferencesUpdate(pydantic.BaseModel):
    keywords: Optional[List[str]] = None
    preferred_locations: Optional[List[str]] = None
    target_companies: Optional[List[str]] = None

@router.get("/")
async def get_preferences(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(UserPreferences))
    prefs = result.scalars().first()
    if not prefs:
        # Create default if none exists
        prefs = UserPreferences(keywords=[], preferred_locations=[], target_companies=[])
        db.add(prefs)
        await db.commit()
    return prefs

@router.patch("/")
async def update_preferences(data: PreferencesUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(UserPreferences))
    prefs = result.scalars().first()
    if not prefs:
        raise HTTPException(status_code=404, detail="Preferences not found")
    
    if data.keywords is not None:
        prefs.keywords = data.keywords
    if data.preferred_locations is not None:
        prefs.preferred_locations = data.preferred_locations
    if data.target_companies is not None:
        prefs.target_companies = data.target_companies
        
    await db.commit()
    return prefs
