# Email Template Sender

A professional, object-oriented Flask application to send beautiful HTML email templates with your resume/portfolio.

## Project Structure

```
EMail/
├── models/
│   └── Config.py
│   └── DataManager.py
│   └── EmailManager.py
│   └── EmailService.py
│   └── EmailTemplate.py
├── static
│   └── email_studio.html
├── app.py                    # Flask application
├── email_manager.py          # OOP email management classes
├── data.json                 # Your resume data
├── requirements.txt          # Python dependencies
├── .env.example              # Environment variables template
├── .env                      # Environment variables (create this)
└── README.md                 # This file
```

## Class Architecture (OOP)

### `Config`
Manages application configuration from environment variables.
- Validates SMTP credentials
- Provides centralized configuration management
- Also configured URL for Email analytics

### `DataManager`
Handles loading and caching of resume data from JSON.
- Caches data for performance
- Provides typed getters for data sections
- Supports manual cache refresh

### `EmailTemplate`
Generates HTML email templates from data.
- Reusable style constants
- Builds individual sections (metrics, experience, stack)
- Complete HTML generation from JSON data and user input data.

### `EmailService`
Handles SMTP email transmission.
- Sends emails via SMTP with proper error handling
- Supports HTML email content
- Robust error recovery

### `EmailManager`
Main orchestrator class coordinating all operations.
- Single interface for all email operations
- Supports single and bulk email sending
- Data caching for improved performance
- Error handling and recovery

## Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Email Credentials

Copy `.env.example` to `.env`:

```bash
cp .env.example .env
```

Edit `.env` with your credentials:
```env
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SENDER_EMAIL=your-email@gmail.com
SENDER_PASSWORD=your-app-password
ANALYTICS_URL=your-analytics-base-url
```

**For Gmail users:**
1. Enable 2-Factor Authentication in your Google account
2. Generate an [App Password](https://support.google.com/accounts/)
3. Use the app password in `.env` (NOT your regular password)

### 3. Update Your Data

Edit `data.json` with your information as per requirements.

### 4. Run the Flask App

```bash
python app.py
```

Open browser: `http://localhost:5000`

## Usage Examples

### Web Interface
```
http://localhost:5000
```
Enter Details of Recipient Email, Recipient Name, Subject, Content and send!


### API - Send Email
```bash
curl -X POST http://localhost:5000/api/send-email \
  -H "Content-Type: application/json" \
  -d '{"email": "recipient@example.com", "subject": "Let'\''s Connect!"}'
```

### Programmatic (Without Flask)

**Single email:**
```python
from email_manager import EmailManager

manager = EmailManager()
success, message = manager.send_email('recipient@example.com', 'Let\'s Connect!')
print(message)
```

**Bulk emails:**
```python
recipients = ['user1@example.com', 'user2@example.com', 'user3@example.com']
results = manager.send_bulk_emails(recipients)

for email, (success, message) in results.items():
    print(f"{email}: {message}")
```

**Get template HTML:**
```python
html = manager.get_template_html()
with open('output.html', 'w') as f:
    f.write(html)
```

See `example_usage.py` for more examples.

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Email template preview |
| GET | `/api/data` | Get resume data as JSON |
| POST | `/api/send-email` | Send email |
| GET | `/send/<email>` | Quick send |


## Application benifits

✅ **Send Email in HTML format** - The emails can be sent in the form of HTML for better interface
✅ **Analytics tool** - Added analytics tool to the email for further analytics
✅ **Short Hand Code Support** - This application supports Short Hand Code for better usability     

## OOP Benefits

✅ **Separation of Concerns** - Each class has single responsibility  
✅ **Reusability** - Use EmailManager outside Flask  
✅ **Testability** - Easy to unit test  
✅ **Maintainability** - Clear structure  
✅ **Extensibility** - Add features easily  
✅ **Performance** - Data caching  
✅ **Error Handling** - Robust exception handling  

## Troubleshooting

**SMTP Authentication failed**
- Check `SENDER_EMAIL` and `SENDER_PASSWORD` in `.env`
- For Gmail, use App Password not regular password
- Ensure 2-Factor Authentication is enabled

**data.json not found**
- Verify `data.json` is in same directory as `app.py`

**Import errors**
- Run: `pip install -r requirements.txt`

## Notes

- Email template generated dynamically from `data.json`
- Also some of the data are dynamically source from the user input
- Data changes automatically reflect in emails
- All Python classes can be used independently
- No external dependencies except Flask for web interface
