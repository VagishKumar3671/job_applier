"""
Celery task definitions.

Scheduled tasks (add to celery beat schedule):
  - scrape_jobs_task     : every 6 hours
  - cleanup_old_jobs     : daily at midnight
  - send_daily_digest    : daily at 08:00
"""
import asyncio
import logging
from datetime import datetime, timedelta, timezone

from celery import Celery
from celery.schedules import crontab
from sqlalchemy import select, delete

from app.core.config import settings
from app.db.session import SessionLocal
from app.db.models import Job, Company, Alert, AlertType
from app.engine.discovery import CompanyCrawler
from app.services.notifications import EmailService

logger = logging.getLogger(__name__)

celery_app = Celery(
    "worker",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)

celery_app.conf.beat_schedule = {
    "scrape-every-6h": {
        "task": "scrape_jobs_task",
        "schedule": crontab(minute=0, hour="*/6"),
    },
    "cleanup-daily": {
        "task": "cleanup_old_jobs",
        "schedule": crontab(minute=0, hour=0),
    },
    "digest-daily": {
        "task": "send_daily_digest_task",
        "schedule": crontab(minute=0, hour=8),
    },
}


# ─── Helpers ──────────────────────────────────────────────────────────────────

def _run(coro):
    """Run an async coroutine safely from a sync Celery task."""
    try:
        loop = asyncio.get_event_loop()
        if loop.is_closed():
            raise RuntimeError
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    return loop.run_until_complete(coro)


# ─── Tasks ────────────────────────────────────────────────────────────────────

@celery_app.task(name="scrape_jobs_task", bind=True, max_retries=3)
def scrape_jobs_task(self):
    """Crawl each company's career page and store new jobs."""
    try:
        return _run(_run_discovery())
    except Exception as exc:
        logger.error(f"Discovery failed: {exc}")
        raise self.retry(exc=exc, countdown=60 * 10)


async def _run_discovery():
    async with SessionLocal() as db:
        result = await db.execute(select(Company))
        companies = result.scalars().all()

        crawler = CompanyCrawler()
        total = 0
        for company in companies:
            logger.info(f"[Discovery] {company.name}")
            jobs = await crawler.extract_jobs_from_career_page(
                company.name, company.website_url or ""
            )
            for job_data in jobs:
                # Deduplicate by apply_link
                existing = await db.execute(
                    select(Job).filter(Job.apply_link == job_data.get("apply_link"))
                )
                if not existing.scalar_one_or_none():
                    db.add(Job(
                        company_id=company.id,
                        role=job_data.get("role", "Unknown"),
                        location=job_data.get("location", "Unknown"),
                        apply_link=job_data.get("apply_link", ""),
                        source=job_data.get("source", "Company Page"),
                        description=job_data.get("description", ""),
                    ))
                    total += 1
        await db.commit()
    return f"Discovery complete — {total} new jobs added."


@celery_app.task(name="cleanup_old_jobs")
def cleanup_old_jobs():
    """Delete jobs older than 30 days after sending expiry alerts for 27-day-old jobs."""
    return _run(_run_cleanup())


async def _run_cleanup():
    cutoff_delete = datetime.now(timezone.utc) - timedelta(days=30)
    cutoff_warn   = datetime.now(timezone.utc) - timedelta(days=27)

    email_svc = EmailService()

    async with SessionLocal() as db:
        # 1. Warn about jobs expiring in 3 days (27 days old, not yet alerted)
        result = await db.execute(
            select(Job).filter(
                Job.scraped_at <= cutoff_warn,
                Job.scraped_at > cutoff_delete,
            )
        )
        expiring = result.scalars().all()

        for job in expiring:
            # Only send once — check alerts table
            alerted = await db.execute(
                select(Alert).filter(
                    Alert.job_id == job.id,
                    Alert.type == AlertType.EXPIRY,
                )
            )
            if not alerted.scalar_one_or_none():
                job_dict = {
                    "role": job.role,
                    "company": "Unknown",   # join in production
                    "match_score": job.match_score,
                    "apply_link": job.apply_link,
                    "last_date_apply": (job.scraped_at + timedelta(days=30)).date(),
                }
                email_svc.send_expiry_alert(settings.EMAIL_FROM, job_dict)
                db.add(Alert(job_id=job.id, type=AlertType.EXPIRY))

        # 2. Delete jobs older than 30 days
        await db.execute(delete(Job).filter(Job.scraped_at <= cutoff_delete))
        await db.commit()
    return "Cleanup complete."


@celery_app.task(name="send_daily_digest_task")
def send_daily_digest_task():
    """Send the daily digest email."""
    return _run(_run_digest())


async def _run_digest():
    async with SessionLocal() as db:
        result = await db.execute(
            select(Job)
            .filter(Job.availability_status == True)
            .order_by(Job.match_score.desc())
            .limit(50)
        )
        jobs = result.scalars().all()

    job_dicts = [
        {
            "role": j.role,
            "company": "—",          # join with Company in production
            "location": j.location,
            "match_score": j.match_score,
            "apply_link": j.apply_link,
            "posting_date": str(j.posting_date.date()) if j.posting_date else "—",
        }
        for j in jobs
    ]
    EmailService().send_daily_digest(settings.EMAIL_FROM, job_dicts)
    return f"Digest sent with {len(job_dicts)} jobs."
