# app/service.py
import smtplib
from email.message import EmailMessage
import logging
from app.config import settings

logger = logging.getLogger("autoflow")

def send_customer_email_sync(to_email: str, subject: str, body: str):
    
    # Enforce a safety check so it doesn't try to hit dead servers during local testing
    if not settings.environment == "production":
        logger.info(f"[MOCK EMAIL] To: {to_email} | Subject: {subject}")
        return

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = "noreply@autoflow.com"
    msg["To"] = to_email
    msg.set_content(body)

    try:
        # standard secure SMTP initialization (Port 587 for STARTTLS)
        with smtplib.SMTP("smtp-relay.brevo.com", 587) as server:
            server.starttls()
            # Credentials safely passed from config settings
            server.login(settings.twilio_account_sid, settings.twilio_auth_token) 
            server.send_message(msg)
            logger.info(f"Successfully sent email notification to {to_email}")
            
    except Exception as e:
        logger.error(f"Failed to deliver SMTP email to {to_email}: {str(e)}")


async def dispatch_automation_alert(background_tasks, to_email: str, customer_name: str):
    
    subject = f"Action Required: Your Autoflow Workspace is Live!"
    body = f"Hello {customer_name},\n\nYour automated pipeline executed successfully. Check your dashboard for logs."
    
    # Hand off the heavy lifting to FastAPI's background threadpool
    background_tasks.add_task(send_customer_email_sync, to_email, subject, body)
    logger.info(f"Email automation queued in BackgroundTasks for {to_email}")