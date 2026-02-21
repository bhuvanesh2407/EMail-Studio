import os

from dotenv import load_dotenv
load_dotenv()

class Config:
    """Configuration management class"""
    
    def __init__(self):
        self.smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        self.smtp_port = int(os.getenv('SMTP_PORT', 587))
        self.sender_email = os.getenv('SENDER_EMAIL')
        self.sender_password = os.getenv('SENDER_PASSWORD')
        self.data_file = os.getenv('DATA_FILE', 'data.json')
        self.analytics_url = os.getenv('ANALYTICS_URL', '')  # e.g., https://ttt.vercel.app
    
    def validate(self) -> bool:
        """Validate configuration"""
        if not self.sender_email or not self.sender_password:
            raise ValueError("SENDER_EMAIL and SENDER_PASSWORD environment variables are required")
        return True
