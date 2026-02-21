from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import smtplib
from typing import Tuple
from models import Config


class EmailService:
    """Handles email sending operations"""
    
    def __init__(self, config: Config):
        self.config = config
        self.config.validate()
    
    def send(self, recipient_email: str, html_content: str, subject: str) -> Tuple[bool, str]:
        """
        Send email to recipient
        
        Args:
            recipient_email: Email address of recipient
            html_content: HTML content of email
            subject: Email subject
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = self.config.sender_email
            msg['To'] = recipient_email
            
            # Attach HTML
            msg.attach(MIMEText(html_content, 'html'))
            
            # Send email
            with smtplib.SMTP(self.config.smtp_server, self.config.smtp_port) as server:
                server.starttls()
                server.login(self.config.sender_email, self.config.sender_password)
                server.send_message(msg)
            
            return True, f"Email sent successfully to {recipient_email}!"
        
        except smtplib.SMTPAuthenticationError:
            return False, "SMTP Authentication failed. Check your email and password."
        except smtplib.SMTPException as e:
            return False, f"SMTP error: {str(e)}"
        except Exception as e:
            return False, f"Error sending email: {str(e)}"
