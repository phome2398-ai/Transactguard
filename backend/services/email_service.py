import smtplib
import logging
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from backend.config import Config
from backend.database import execute

logger = logging.getLogger(__name__)

class EmailService:
    @staticmethod
    def send_officer_alert(ticket_id, transaction_id, user_id, amount, institution, problem, action="Please check the transaction and update the ticket."):
        """
        Send a structured email alert to the responsible officer (PDR Section 16).
        If email fails, log the failure and record in notifications, but DO NOT disrupt ticket creation.
        """
        subject = f"Transaction Problem Alert – {ticket_id}"
        recipient = Config.OFFICER_ALERT_EMAIL
        
        # Structured body according to PDR Section 16
        body_text = (
            f"TRANSACTION PROBLEM ALERT\n"
            f"-----------------------------------------\n"
            f"Subject: {subject}\n"
            f"Transaction ID: {transaction_id}\n"
            f"Amount: Rs. {float(amount):.2f}\n"
            f"Institution: {institution}\n"
            f"Problem: {problem}\n"
            f"Ticket ID: {ticket_id}\n"
            f"Action: {action}\n"
            f"-----------------------------------------\n"
            f"System: Transaction Problem Detection and Alert System\n"
        )

        msg = MIMEMultipart()
        msg['Subject'] = subject
        msg['From'] = Config.SMTP_USERNAME or "alert@transaction-system.local"
        msg['To'] = recipient
        msg.attach(MIMEText(body_text, 'plain'))

        now_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        try:
            # If default test port or unconfigured dummy, test connectivity with a short timeout
            server = smtplib.SMTP(Config.SMTP_SERVER, Config.SMTP_PORT, timeout=2)
            if Config.SMTP_USE_TLS:
                server.starttls()
            if Config.SMTP_USERNAME and Config.SMTP_PASSWORD:
                server.login(Config.SMTP_USERNAME, Config.SMTP_PASSWORD)
            server.send_message(msg)
            server.quit()
            logger.info(f"Email alert sent successfully for ticket {ticket_id} to {recipient}")
            return {"success": True, "message": f"Alert email delivered to {recipient}"}
        except Exception as e:
            error_msg = f"Failed to deliver email alert to {recipient}: {str(e)}"
            logger.warning(error_msg)
            
            # Record notification delivery failure in database audit as required by PDR
            try:
                execute("""
                    INSERT INTO notifications (user_id, ticket_id, message, channel, sent_at, read_status)
                    VALUES (?, ?, ?, 'email_failed', ?, 0);
                """, (user_id, ticket_id, f"Email delivery failed: {str(e)}", now_str))
            except Exception as db_err:
                logger.error(f"Failed to record email failure in notifications: {db_err}")

            return {"success": False, "error": str(e), "message": "Email delivery failed; failure recorded in database."}
