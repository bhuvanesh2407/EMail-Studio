
import datetime
import hashlib
import json
from typing import Any, Dict, Optional, Tuple
import uuid
from . import Config, DataManager, EmailService, EmailTemplate


class EmailManager:
    """Main manager class that coordinates all email operations"""
    
    def __init__(self, config: Config = None, data_file: str = None):
        self.config = config or Config()
        self.data_manager = DataManager(data_file or self.config.data_file)
        self.email_service = EmailService(self.config)
    
    @staticmethod
    def generate_tracking_id(recipient_email: str, use_uuid: bool = False) -> str:
        """
        Generate a unique tracking ID for analytics
        
        Args:
            recipient_email: Email address to generate ID from
            use_uuid: If True, generates a random UUID; if False, generates from email hash
            
        Returns:
            Unique tracking ID string
        """
        if use_uuid:
            return str(uuid.uuid4())
        else:
            # Create deterministic ID from email hash
            return hashlib.sha256(recipient_email.encode()).hexdigest()[:16]
    
    def get_template_html(self, recipient_email: Optional[str] = None, email_subject: Optional[str] = None) -> str:
        """Get rendered HTML template
        
        Args:
            recipient_email: Email address of recipient (for tracking URLs)
            email_subject: Subject line of the email (for tracking URLs)
            
        Returns:
            HTML template string with optional analytics pixel
        """
        data = self.data_manager.load_data()
        # Generate tracking ID from recipient email if analytics enabled
        tracking_id = self.generate_tracking_id(recipient_email) if self.config.analytics_url and recipient_email else None
        template = EmailTemplate(data, self.config.analytics_url, tracking_id, recipient_email, email_subject)
        return template.generate()
    
    def get_data(self) -> Dict[str, Any]:
        """Get all data"""
        return self.data_manager.load_data()
    
    def _save_email_metadata(self, recipient_email: str, subject: str, tracking_id: Optional[str]) -> None:
        """Save email metadata for analytics tracking
        
        Args:
            recipient_email: Email address of recipient
            subject: Email subject line
            tracking_id: Tracking ID for analytics
        """
        if not tracking_id:
            return
        
        metadata = {
            'timestamp': datetime.utcnow().isoformat(),
            'tracking_id': tracking_id,
            'from_email': self.config.sender_email,
            'to_email': recipient_email,
            'subject': subject,
            'event_type': 'email_sent'
        }
        
        metadata_file = 'email_metadata.jsonl'
        try:
            with open(metadata_file, 'a') as f:
                f.write(json.dumps(metadata) + '\n')
        except Exception as e:
            print(f"Error saving metadata: {e}")
    
    def send_email(self, recipient_email: str, subject: str = "Let's Connect!") -> Tuple[bool, str]:
        """
        Send email to recipient with current template
        
        Args:
            recipient_email: Email address of recipient
            subject: Email subject line
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        try:
            # Generate tracking ID from recipient email if analytics enabled
            tracking_id = self.generate_tracking_id(recipient_email) if self.config.analytics_url else None
            html_content = self.get_template_html(recipient_email, subject)
            success, message = self.email_service.send(recipient_email, html_content, subject)
            
            # Save metadata if email sent successfully and analytics enabled
            if success and tracking_id:
                self._save_email_metadata(recipient_email, subject, tracking_id)
            
            return success, message
        except Exception as e:
            return False, f"Error: {str(e)}"
    
    def send_bulk_emails(self, recipients: list, subject: str = "Let's Connect!") -> Dict[str, Tuple[bool, str]]:
        """
        Send emails to multiple recipients
        
        Args:
            recipients: List of email addresses
            subject: Email subject line
            
        Returns:
            Dictionary mapping email to (success, message) tuple
        """
        results = {}
        
        for email in recipients:
            # Generate unique tracking ID for each recipient if analytics enabled
            tracking_id = self.generate_tracking_id(email) if self.config.analytics_url else None
            html_content = self.get_template_html(email, subject)
            success, message = self.email_service.send(email, html_content, subject)
            results[email] = (success, message)
        
        return results
    
    def refresh_data(self):
        """Refresh cached data"""
        self.data_manager.refresh()
