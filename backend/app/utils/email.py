"""Async email helper — SMTP or SendGrid backend."""
import logging
from app.config import get_settings

logger = logging.getLogger(__name__)


async def send_alert_email(subject: str, body_text: str, body_html: str | None = None) -> bool:
    settings = get_settings()
    if not settings.alert_email_to:
        logger.warning("ALERT_EMAIL_TO not configured — skipping email")
        return False

    if settings.email_backend == "sendgrid":
        return await _send_sendgrid(subject, body_text, body_html, settings)
    return await _send_smtp(subject, body_text, body_html, settings)


async def _send_smtp(subject: str, body_text: str, body_html: str | None, settings) -> bool:
    try:
        import aiosmtplib
        from email.mime.multipart import MIMEMultipart
        from email.mime.text import MIMEText

        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = settings.smtp_user
        msg["To"] = settings.alert_email_to
        msg.attach(MIMEText(body_text, "plain"))
        if body_html:
            msg.attach(MIMEText(body_html, "html"))

        await aiosmtplib.send(
            msg,
            hostname=settings.smtp_host,
            port=settings.smtp_port,
            username=settings.smtp_user,
            password=settings.smtp_pass,
            start_tls=True,
        )
        logger.info("Alert email sent to %s", settings.alert_email_to)
        return True
    except Exception as exc:
        logger.error("Failed to send alert email via SMTP: %s", exc)
        return False


async def _send_sendgrid(subject: str, body_text: str, body_html: str | None, settings) -> bool:
    try:
        import httpx
        payload = {
            "personalizations": [{"to": [{"email": settings.alert_email_to}]}],
            "from": {"email": settings.smtp_user or "noreply@yourdomain.com"},
            "subject": subject,
            "content": [{"type": "text/plain", "value": body_text}],
        }
        if body_html:
            payload["content"].append({"type": "text/html", "value": body_html})

        async with httpx.AsyncClient() as client:
            resp = await client.post(
                "https://api.sendgrid.com/v3/mail/send",
                json=payload,
                headers={"Authorization": f"Bearer {settings.sendgrid_api_key}"},
                timeout=10,
            )
        resp.raise_for_status()
        logger.info("Alert email sent via SendGrid to %s", settings.alert_email_to)
        return True
    except Exception as exc:
        logger.error("Failed to send alert email via SendGrid: %s", exc)
        return False
