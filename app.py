import traceback

from flask import Flask, render_template, request, jsonify, send_file
import os
import json
from datetime import datetime
from email_manager import EmailManager
app = Flask(__name__)

email_manager = EmailManager()

@app.route('/')
def studio():
    """Email Studio - Send emails with preview (Dashboard)"""
    return send_file('static/email_studio.html', mimetype='text/html')


@app.route('/index')
def index():
    """Display the email template"""
    data = email_manager.get_data()
    return render_template('index.html', data=data)


@app.route('/preview')
def preview():
    """Get email HTML preview
    
    Query parameters:
    - email: Recipient email for personalized tracking (optional)
    - subject: Email subject for tracking (optional)
    Example: /preview?email=test@example.com&subject=Hello
    """
    try:
        recipient_email = request.args.get('email', 'preview@example.com')
        email_subject = request.args.get('subject', "Let's Connect!")
        recipient_name = request.args.get('recipient_name','')
        company_name = request.args.get('company_name','')
        expertise = request.args.get('expertise','')
        custom_message = request.args.get('custom_message','')
        specific_area = request.args.get('specific_area','')
        preview_mode = True
        
        html = email_manager.get_template_html(recipient_email, email_subject, recipient_name, company_name, specific_area, expertise, custom_message, preview_mode)
        return html
    except Exception as e:
        print(f"Error generating preview: {e}")
        print("detailed traceback:")
        traceback.print_exc()
        return f'<p style="color: red; padding: 20px;">Error generating preview: {str(e)}</p>', 500


@app.route('/api/data')
def get_data():
    """API endpoint to get JSON data"""
    data = email_manager.get_data()
    return jsonify(data)


@app.route('/api/send-email', methods=['POST'])
def api_send_email():
    """API endpoint to send email
    
    Request JSON:
    {
        "email": "recipient@example.com",
        "subject": "Let's Connect!"
    }
    """
    try:
        json_data = request.get_json()
        recipient_email = json_data.get('email')
        subject = json_data.get('subject', 'Let\'s Connect!')
        
        if not recipient_email:
            return jsonify({'success': False, 'message': 'Email address required'}), 400
        
        success, message = email_manager.send_email(recipient_email, subject)
        return jsonify({'success': success, 'message': message}), 200 if success else 400
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@app.route('/send/<recipient_email>')
def send(recipient_email):
    """Send email to recipient
    
    Query parameters:
    - subject: Email subject (default: "Let's Connect!")
    """
    subject = request.args.get('subject', 'Let\'s Connect!')
    success, message = email_manager.send_email(recipient_email, subject)
    return jsonify({'success': success, 'message': message})


@app.route('/track', methods=['GET'])
def track_email_open():
    """Analytics endpoint to track email opens
    
    This endpoint is called by the tracking pixel in emails.
    Query parameters:
    - id: Tracking ID (provided by the email system)
    """
    tracking_id = request.args.get('id', 'unknown')
    user_agent = request.headers.get('User-Agent', '')
    ip_address = request.headers.get('X-Forwarded-For', request.remote_addr)
    
    # Load metadata for this tracking ID
    email_metadata = {}
    metadata_file = 'email_metadata.jsonl'
    
    if os.path.exists(metadata_file):
        try:
            with open(metadata_file, 'r') as f:
                for line in f:
                    if line.strip():
                        data = json.loads(line)
                        if data.get('tracking_id') == tracking_id:
                            email_metadata = data
                            break
        except Exception as e:
            print(f"Error reading metadata: {e}")
    
    # Log comprehensive analytics data
    analytics_data = {
        'timestamp': datetime.utcnow().isoformat(),
        'tracking_id': tracking_id,
        'from_email': email_metadata.get('from_email', 'unknown'),
        'to_email': email_metadata.get('to_email', 'unknown'),
        'subject': email_metadata.get('subject', 'No subject'),
        'user_agent': user_agent,
        'ip_address': ip_address,
        'event_type': 'email_opened',
        'email_sent_at': email_metadata.get('timestamp', 'unknown')
    }
    
    # Create analytics log file if it doesn't exist
    analytics_file = 'email_analytics.jsonl'
    with open(analytics_file, 'a') as f:
        f.write(json.dumps(analytics_data) + '\n')
    
    # Return a 1x1 transparent pixel (GIF)
    # This is the minimal pixel response
    pixel = b'\x47\x49\x46\x38\x39\x61\x01\x00\x01\x00\x80\x00\x00\xff\xff\xff\x00\x00\x00\x21\xf9\x04\x01\x0a\x00\x01\x00\x2c\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02\x4d\x01\x00\x3b'
    
    return pixel, 200, {'Content-Type': 'image/gif'}


@app.route('/api/analytics', methods=['GET'])
def get_analytics():
    """Get email analytics data
    
    Returns all tracked email opens with comprehensive details
    Optional query parameters:
    - tracking_id: Filter by specific tracking ID
    - to_email: Filter by recipient email
    """
    try:
        tracking_id_filter = request.args.get('tracking_id')
        to_email_filter = request.args.get('to_email')
        
        analytics_file = 'email_analytics.jsonl'
        analytics_data = []
        
        if os.path.exists(analytics_file):
            with open(analytics_file, 'r') as f:
                for line in f:
                    if line.strip():
                        data = json.loads(line)
                        
                        # Apply filters if provided
                        if tracking_id_filter and data.get('tracking_id') != tracking_id_filter:
                            continue
                        if to_email_filter and data.get('to_email') != to_email_filter:
                            continue
                        
                        analytics_data.append(data)
        
        # Calculate insights
        unique_recipients = set(item.get('to_email') for item in analytics_data)
        unique_ips = set(item.get('ip_address') for item in analytics_data)
        
        # Email-wise statistics
        email_stats = {}
        for item in analytics_data:
            email = item.get('to_email', 'unknown')
            if email not in email_stats:
                email_stats[email] = {
                    'to_email': email,
                    'from_email': item.get('from_email'),
                    'subject': item.get('subject'),
                    'total_opens': 0,
                    'opens': []
                }
            email_stats[email]['total_opens'] += 1
            email_stats[email]['opens'].append({
                'timestamp': item.get('timestamp'),
                'ip_address': item.get('ip_address'),
                'user_agent': item.get('user_agent')
            })
        
        return jsonify({
            'success': True,
            'summary': {
                'total_emails_opened': len(analytics_data),
                'unique_recipients': len(unique_recipients),
                'unique_ip_addresses': len(unique_ips)
            },
            'email_statistics': list(email_stats.values()),
            'all_opens': analytics_data
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@app.route('/api/email-metadata', methods=['GET'])
def get_email_metadata():
    """Get metadata about sent emails
    
    Returns information about emails that were sent
    """
    try:
        metadata_file = 'email_metadata.jsonl'
        metadata = []
        
        if os.path.exists(metadata_file):
            with open(metadata_file, 'r') as f:
                for line in f:
                    if line.strip():
                        metadata.append(json.loads(line))
        
        return jsonify({
            'success': True,
            'total_sent': len(metadata),
            'emails': metadata
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@app.route('/api/analytics-dashboard', methods=['GET'])
def analytics_dashboard():
    """Get comprehensive analytics dashboard data
    
    Returns summary, email metadata, and open events
    """
    try:
        # Load metadata
        metadata_file = 'email_metadata.jsonl'
        metadata_list = []
        if os.path.exists(metadata_file):
            with open(metadata_file, 'r') as f:
                for line in f:
                    if line.strip():
                        metadata_list.append(json.loads(line))
        
        # Load analytics
        analytics_file = 'email_analytics.jsonl'
        analytics_data = []
        if os.path.exists(analytics_file):
            with open(analytics_file, 'r') as f:
                for line in f:
                    if line.strip():
                        analytics_data.append(json.loads(line))
        
        # Build comprehensive dashboard
        dashboard = {
            'success': True,
            'summary': {
                'total_emails_sent': len(metadata_list),
                'total_opens': len(analytics_data),
                'unique_recipients': len(set(item.get('to_email') for item in metadata_list)),
                'open_rate': round((len(analytics_data) / max(len(metadata_list), 1)) * 100, 2)
            },
            'sent_emails': metadata_list,
            'open_events': analytics_data,
            'email_performance': _calculate_email_performance(metadata_list, analytics_data)
        }
        
        return jsonify(dashboard)
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


def _calculate_email_performance(metadata_list, analytics_data):
    """Calculate performance metrics for each email"""
    performance = {}
    
    for email_meta in metadata_list:
        tracking_id = email_meta.get('tracking_id')
        opens = [a for a in analytics_data if a.get('tracking_id') == tracking_id]
        
        performance[tracking_id] = {
            'to_email': email_meta.get('to_email'),
            'from_email': email_meta.get('from_email'),
            'subject': email_meta.get('subject'),
            'sent_at': email_meta.get('timestamp'),
            'total_opens': len(opens),
            'first_open': opens[0].get('timestamp') if opens else None,
            'last_open': opens[-1].get('timestamp') if opens else None,
            'open_locations': list(set(o.get('ip_address') for o in opens)),
            'clients': list(set(o.get('user_agent') for o in opens if o.get('user_agent')))
        }
    
    return list(performance.values())


if __name__ == '__main__':
    app.run(debug=True, port=5000)
