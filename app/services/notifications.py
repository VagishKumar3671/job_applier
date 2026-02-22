"""
Email notification service using Python's standard SMTP library (smtplib).
No third-party email SDK required — works with Gmail, Outlook, and any SMTP relay.

Gmail setup:
  1. Enable 2-Step Verification on your Google account.
  2. Create an App Password (Google Account → Security → App Passwords).
  3. Set SMTP_USERNAME and SMTP_PASSWORD in .env.

Outlook / Office 365:
  SMTP_HOST=smtp.office365.com  SMTP_PORT=587
"""
import smtplib
import logging
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import List, Dict, Any

from app.core.config import settings

logger = logging.getLogger(__name__)


def _build_digest_html(jobs: List[Dict[str, Any]]) -> str:
    rows = ""
    for job in jobs:
        rows += f"""
        <tr style="border-bottom:1px solid #eee;">
          <td style="padding:8px;">{job.get('role','—')}</td>
          <td style="padding:8px;">{job.get('company','—')}</td>
          <td style="padding:8px;">{job.get('location','—')}</td>
          <td style="padding:8px;">{job.get('posting_date','—')}</td>
          <td style="padding:8px;font-weight:bold;">{job.get('match_score',0):.1f}%</td>
          <td style="padding:8px;"><a href="{job.get('apply_link','#')}">Apply →</a></td>
        </tr>"""

    return f"""
    <html><body style="font-family:Arial,sans-serif;color:#333;">
      <h2 style="color:#4f46e5;">📋 Your Daily Job Digest</h2>
      <table style="border-collapse:collapse;width:100%;font-size:14px;">
        <thead>
          <tr style="background:#4f46e5;color:#fff;">
            <th style="padding:10px;">Role</th>
            <th style="padding:10px;">Company</th>
            <th style="padding:10px;">Location</th>
            <th style="padding:10px;">Posted</th>
            <th style="padding:10px;">Match</th>
            <th style="padding:10px;">Link</th>
          </tr>
        </thead>
        <tbody>{rows}</tbody>
      </table>
      <p style="color:#888;font-size:12px;margin-top:20px;">
        Powered by Job Intelligence Automation System
      </p>
    </body></html>"""


def _send_smtp(to_email: str, subject: str, html_body: str):
    """Low-level helper — opens a fresh STARTTLS connection per call."""
    if not settings.SMTP_USERNAME or not settings.SMTP_PASSWORD:
        logger.warning("SMTP credentials not configured — skipping email.")
        return

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = settings.EMAIL_FROM
    msg["To"] = to_email
    msg.attach(MIMEText(html_body, "html"))

    try:
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
            server.ehlo()
            server.starttls()
            server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
            server.sendmail(settings.EMAIL_FROM, to_email, msg.as_string())
        logger.info(f"Email sent → {to_email}: {subject}")
    except smtplib.SMTPException as exc:
        logger.error(f"SMTP error: {exc}")


class EmailService:
    # ── Public API ──────────────────────────────────────────────────────────

    def send_daily_digest(self, to_email: str, jobs: List[Dict[str, Any]]):
        """Send a styled HTML table of top matching jobs."""
        if not jobs:
            logger.info("No jobs to include in digest — skipping.")
            return
        html = _build_digest_html(jobs)
        _send_smtp(to_email, "🧠 Your Daily Job Intelligence Digest", html)

    def send_immediate_alert(self, to_email: str, job: Dict[str, Any]):
        """Fire immediately when a new high-match job is discovered."""
        html = f"""
        <html><body style="font-family:Arial,sans-serif;color:#333;">
          <h2 style="color:#059669;">🚀 New Job Match!</h2>
          <table style="border-collapse:collapse;font-size:15px;">
            <tr><td style="padding:6px;font-weight:bold;">Role</td>
                <td style="padding:6px;">{job.get('role')}</td></tr>
            <tr><td style="padding:6px;font-weight:bold;">Company</td>
                <td style="padding:6px;">{job.get('company')}</td></tr>
            <tr><td style="padding:6px;font-weight:bold;">Location</td>
                <td style="padding:6px;">{job.get('location')}</td></tr>
            <tr><td style="padding:6px;font-weight:bold;">Match Score</td>
                <td style="padding:6px;color:#059669;font-size:18px;">
                  {job.get('match_score', 0):.1f}%</td></tr>
          </table>
          <p style="margin-top:16px;">
            <a href="{job.get('apply_link','#')}"
               style="background:#4f46e5;color:#fff;padding:10px 20px;
                      text-decoration:none;border-radius:6px;">
              Apply Now →
            </a>
          </p>
        </body></html>"""
        _send_smtp(to_email, f"🚀 New Match: {job.get('role')} @ {job.get('company')}", html)

    def send_expiry_alert(self, to_email: str, job: Dict[str, Any]):
        """Warn the user 3 days before a job listing is deleted."""
        html = f"""
        <html><body style="font-family:Arial,sans-serif;color:#333;">
          <h2 style="color:#dc2626;">⏰ Job Expiring in 3 Days</h2>
          <p>The following listing will be removed from your dashboard on
             <strong>{job.get('last_date_apply','unknown date')}</strong>:</p>
          <ul>
            <li><strong>Role:</strong> {job.get('role')}</li>
            <li><strong>Company:</strong> {job.get('company')}</li>
            <li><strong>Match:</strong> {job.get('match_score', 0):.1f}%</li>
          </ul>
          <a href="{job.get('apply_link','#')}"
             style="background:#dc2626;color:#fff;padding:10px 20px;
                    text-decoration:none;border-radius:6px;">
            Apply Before It's Gone →
          </a>
        </body></html>"""
        _send_smtp(to_email, f"⏰ Expiring Soon: {job.get('role')} @ {job.get('company')}", html)
