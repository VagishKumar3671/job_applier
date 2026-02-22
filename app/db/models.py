import enum
import uuid
from datetime import datetime
from typing import List, Optional
from sqlalchemy import Column, String, Boolean, DateTime, Float, ForeignKey, Text, Enum, JSON, Table
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

class Base(DeclarativeBase):
    pass

class VerificationStatus(enum.Enum):
    VERIFIED = "Verified"
    MEDIUM_RISK = "Medium Risk"
    RISKY = "Risky"

class AlertType(enum.Enum):
    DAILY_DIGEST = "Daily Digest"
    IMMEDIATE = "Immediate"
    EXPIRY = "Expiry"

class Company(Base):
    __tablename__ = "companies"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    website_url: Mapped[Optional[str]] = mapped_column(String(512))
    linkedin_url: Mapped[Optional[str]] = mapped_column(String(512))
    verification_score: Mapped[VerificationStatus] = mapped_column(Enum(VerificationStatus), default=VerificationStatus.MEDIUM_RISK)
    verification_details: Mapped[Optional[dict]] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    jobs = relationship("Job", back_populates="company", cascade="all, delete-orphan")

class Job(Base):
    __tablename__ = "jobs"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("companies.id"))
    role: Mapped[str] = mapped_column(String(255), index=True)
    location: Mapped[str] = mapped_column(String(255), index=True)
    posting_date: Mapped[Optional[datetime]] = mapped_column(DateTime, index=True)
    availability_status: Mapped[bool] = mapped_column(Boolean, default=True)
    apply_link: Mapped[str] = mapped_column(Text, unique=True)
    last_date_apply: Mapped[Optional[datetime]] = mapped_column(DateTime)
    hr_email: Mapped[Optional[str]] = mapped_column(String(255))
    hr_phone: Mapped[Optional[str]] = mapped_column(String(50))
    source: Mapped[str] = mapped_column(String(100))
    description: Mapped[str] = mapped_column(Text)
    scraped_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    match_score: Mapped[float] = mapped_column(Float, default=0.0)

    company = relationship("Company", back_populates="jobs")
    alerts = relationship("Alert", back_populates="job", cascade="all, delete-orphan")

class UserPreferences(Base):
    __tablename__ = "user_preferences"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    keywords: Mapped[List[str]] = mapped_column(ARRAY(String))
    preferred_locations: Mapped[List[str]] = mapped_column(ARRAY(String))
    target_companies: Mapped[List[str]] = mapped_column(ARRAY(String))
    resume_text: Mapped[Optional[str]] = mapped_column(Text)
    # Note: Embedding storage should ideally use pgvector, but we'll use a JSON/Pickle fallback if pgvector isn't available
    resume_embedding: Mapped[Optional[List[float]]] = mapped_column(ARRAY(Float))

class Alert(Base):
    __tablename__ = "alerts"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    job_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("jobs.id"))
    type: Mapped[AlertType] = mapped_column(Enum(AlertType))
    sent_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    job = relationship("Job", back_populates="alerts")
