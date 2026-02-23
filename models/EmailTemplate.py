from typing import Optional
from urllib.parse import quote
from typing import Dict, Any

class EmailTemplate:
    """Generates HTML email template from data"""

    BASE_STYLE = {
        'body': 'margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, \'Segoe UI\', Roboto, \'Helvetica Neue\', sans-serif; background-color: #fafbfc; color: #1f2937;',
        'container': 'max-width: 650px; margin: 20px auto; background: #ffffff; box-shadow: 0 1px 3px rgba(0,0,0,0.08);',
        'header': 'display: flex; justify-content: space-between; overflow: auto; border-bottom: 1px solid #e5e7eb; background-color: #f3f4f6;',
        'section': 'padding: 32px 30px;',
        'metric_card': 'background: #f3f4f6; padding: 16px; border-radius: 8px; text-align: center;'
    }
    
    def __init__(self, data: Dict[str, Any], analytics_url: Optional[str] = None, tracking_id: Optional[str] = None, recipient_email: Optional[str] = None, email_subject: Optional[str] = None, preview_mode: bool = False):
        self.data = data
        self.analytics_url = analytics_url
        self.tracking_id = tracking_id
        self.recipient_email = recipient_email
        self.email_subject = email_subject
        self.preview_mode = preview_mode
    
    def _build_metrics_html(self) -> str:
        """Generate metrics section HTML"""
        metrics = self.data.get('metrics', [])
        html_parts = []
        
        for metric in metrics:  
            html_parts.append(f'''
        <div style="display: inline-block; width: 45%; margin-right: 4%; vertical-align: top; margin-bottom: 20px;">
            <div style="{self.BASE_STYLE['metric_card']}">
                <p style="margin: 0; font-size: 22px; font-weight: 700; color: #000;">{metric['number']}</p>
                <p style="margin: 4px 0 0 0; font-size: 12px; color: #6b7280;">{metric['label']}</p>
            </div>
        </div>''')
        
        return '\n'.join(html_parts)
    
    def _build_experience_html(self) -> str:
        """Generate experience section HTML"""
        experience = self.data.get('experience', [])
        html_parts = []
        
        for idx, exp in enumerate(experience):
            is_last = idx == len(experience) - 1
            border_style = 'padding-bottom: 0;' if is_last else 'padding-bottom: 20px; border-bottom: 1px solid #e5e7eb;'
            
            html_parts.append(f'''
        <div style="margin-bottom: 20px; {border_style}">
            <p style="margin: 0; font-size: 14px; font-weight: 600; color: #000;">{exp['company']} — <span style="margin: 0; font-size: 14px; font-weight: 600; color: #000">{exp['role']}</span></p>
            <p style="margin: 4px 0 8px 0; font-size: 12px; color: #9ca3af;">{exp['period']}</p>
            <p style="margin: 0; font-size: 13px; color: #374151; line-height: 1.6;">{exp['description']}</p>
        </div>''')
        
        return '\n'.join(html_parts)
    
    def _build_stack_html(self) -> str:
        """Generate tech stack HTML (max 5 per line)"""
        stack = self.data.get('stack', [])
        if not stack:
            return ''

        lines = []
        line_spans = []

        for i, tech in enumerate(stack, start=1):
            line_spans.append(
                f'<span style="display: inline-block; padding: 6px 12px; '
                f'background: #e0e7ff; color: #4f46e5; font-size: 12px; '
                f'font-weight: 500; border-radius: 20px; margin: 0 6px 6px 0; '
                f'white-space: normal; word-wrap: break-word; overflow-wrap: break-word; '
                f'text-align: center;">{tech}</span>'
            )

            if i % 5 == 0:
                lines.append(
                    f'<div style="margin-bottom: 6px; font-size: 0;">{"".join(line_spans)}</div>'
                )
                line_spans = []

        if line_spans:
            lines.append(
                f'<div style="margin-bottom: 6px; font-size: 0;">{"".join(line_spans)}</div>'
            )

        return ''.join(lines)

    def _build_featured_work_html(self) -> str:
        """Generate featured work HTML"""
        featured = self.data.get('featured', [])
        if not featured:
            return ""
        
        html_parts = []
        
        for item in featured:
            project_name = item.get('name', 'Project Name')
            desc = item.get('description', 'Brief description of the project.')
            link = item.get('link', '#')

            html_parts.append(f'''
                <div style="margin-bottom: 15px; border-bottom: 1px solid #d4cece; padding-bottom: 15px;">
                    <p style="margin: 0; font-size: 14px; font-weight: 600; color: #000;">{project_name}</p>
                    <p style="margin: 0; font-size: 13px; color: #374151; line-height: 1.6;">{desc}</p>
                    {f'<a href="{self._build_click_tracked_link(link, f"featured_{featured.index(item)}")}" target="_blank" style="display: inline-block; padding: 8px 16px; background-color: #4f46e5; color: white; text-decoration: none; border-radius: 6px; font-size: 14px; margin-top: 10px;">View Project</a>' if link and link != "#" else ''}
                </div> 
            ''')
        
        return '\n'.join(html_parts)

    def _build_analytics_pixel(self) -> str:
        """Generate analytics tracking pixel for email opens
        
        Format: {analytics_url}/track/open?email={recipient_email}&subject={email_subject}&final_url={final_url}
        """
        if not self.analytics_url or not self.recipient_email or not self.email_subject:
            return ''
        
        if self.preview_mode:
            return ''
        
        # Build tracking URL for email open event
        # final_url can be any reference URL - using email open as the reference
        encoded_subject = quote(self.email_subject, safe='')
        final_url = quote('email_open', safe='')
        tracking_url = f"https://{self.analytics_url}/track/open?email={self.recipient_email}&subject={encoded_subject}&final_url={final_url}"
        
        # Return 1x1 transparent pixel that calls the tracking URL
        return f'<img src="{tracking_url}" width="1" height="1" alt="" style="display:none; width:1px; height:1px;" />'
    
    def _build_click_tracked_link(self, url: str, link_name: str) -> str:
        """Wrap a URL with click tracking
        
        Format: {analytics_url}/track/click?email={recipient_email}&subject={email_subject}&link={link_url}&final_url={final_url}
        
        Args:
            url: Original URL to track
            link_name: Name/identifier for the link (e.g., 'featured_link', 'linkedin')
            
        Returns:
            Tracked URL that tracks the click and redirects to original URL
        """
        if not self.analytics_url or not self.recipient_email or not self.email_subject:
            return url
        
        if self.preview_mode:
            return ''
        
        # Encode subject and original URL
        encoded_subject = quote(self.email_subject, safe='')
        encoded_url = quote(url, safe=':/?#[]@!$&\'()*+,;=')
        
        # Build tracking URL for click event
        # Format: https://analytics-service.com/track/click?email=user@example.com&subject=Subject&link=https://url.com&final_url=https://url.com
        tracked_url = f"https://{self.analytics_url}/track/click?email={self.recipient_email}&subject={encoded_subject}&link={encoded_url}&final_url={encoded_url}"
        return tracked_url

    def _build_header_html(self) -> str:
        """Generate Header Section HTML"""
        html_parts = []
        image = self.data.get('personal', {}).get('image', '')
        name = self.data.get('personal', {}).get('name', 'Your Name')
        designation = self.data.get('personal', {}).get('title', '')
        location = self.data.get('personal', {}).get('city', '')
        contact = self.data.get('personal', {}).get('phone', [])
        email = self.data.get('personal', {}).get('email', '')
        html_links = [f'<a style="text-decoration: none; color: inherit;" href="tel:{c}">{c}</a>' for c in contact]
        final_contact = ' • '.join(html_links)
        html_parts.append(f'''
            <div style="display: inline; margin-top: 30px; padding: 20px;">
                <h1 style="margin: 0; font-size: 32px; font-weight: 700; letter-spacing: -0.5px; color: #0D0D0D; "> {name} </h1>
                <p style="margin: 8px 0 0 0; font-size: 13px; color: #6b7280; letter-spacing: 0.5px; text-transform: uppercase; font-weight: 500; "> {designation} </p>
                <p style="display: flex; margin-bottom: 5px; ">
                    <svg xmlns="http://www.w3.org/2000/svg" height="24px" viewBox="0 -960 960 960" width="24px" fill="#6b7280">
                        <path d="M307-113.5Q240-147 240-200q0-24 14.5-44.5T295-280l63 59q-9 4-19.5 9T322-200q13 16 60 28t98 12q51 0 98.5-12t60.5-28q-7-8-18-13t-21-9l62-60q28 16 43 36.5t15 45.5q0 53-67 86.5T480-80q-106 0-173-33.5ZM481-300q99-73 149-146.5T680-594q0-102-65-154t-135-52q-70 0-135 52t-65 154q0 67 49 139.5T481-300Zm-1 100Q339-304 269.5-402T200-594q0-71 25.5-124.5T291-808q40-36 90-54t99-18q49 0 99 18t90 54q40 36 65.5 89.5T760-594q0 94-69.5 192T480-200Zm0-320q33 0 56.5-23.5T560-600q0-33-23.5-56.5T480-680q-33 0-56.5 23.5T400-600q0 33 23.5 56.5T480-520Zm0-80Z" />
                    </svg>
                    <span style="margin-left: 5px; font-size: 15px; font-weight: 500;">{location}</span>
                </p>
                <p style="display: flex; margin: 0px; margin-bottom: 5px; ">
                    <svg xmlns="http://www.w3.org/2000/svg" height="24px" viewBox="0 -960 960 960" width="24px" fill="#6b7280">
                        <path d="M798-120q-125 0-247-54.5T329-329Q229-429 174.5-551T120-798q0-18 12-30t30-12h162q14 0 25 9.5t13 22.5l26 140q2 16-1 27t-11 19l-97 98q20 37 47.5 71.5T387-386q31 31 65 57.5t72 48.5l94-94q9-9 23.5-13.5T670-390l138 28q14 4 23 14.5t9 23.5v162q0 18-12 30t-30 12ZM241-600l66-66-17-94h-89q5 41 14 81t26 79Zm358 358q39 17 79.5 27t81.5 13v-88l-94-19-67 67ZM241-600Zm358 358Z" />
                    </svg>
                    <span style="margin-left: 5px;font-size: 15px; font-weight: 500;">
                        {final_contact}
                    </span>
                </p>
                <p style="display: flex; margin: 0px; margin-bottom: 5px;">
                    <svg xmlns="http://www.w3.org/2000/svg" height="24px" viewBox="0 -960 960 960" width="24px" fill="#6b7280">
                        <path
                        d="M160-160q-33 0-56.5-23.5T80-240v-480q0-33 23.5-56.5T160-800h640q33 0 56.5 23.5T880-720v480q0 33-23.5 56.5T800-160H160Zm320-280L160-640v400h640v-400L480-440Zm0-80 320-200H160l320 200ZM160-640v-80 480-400Z" />
                    </svg>
                    <span style="margin-left: 5px; font-size: 15px; font-weight: 500;"><a style="text-decoration: none; color: inherit;"
                        href="mailto:{email}">{email}</a>
                    </span>
                </p>
            </div>
            <img src="{image}" width="180" alt="">
        ''')

        return '\n'.join(html_parts)

    def _build_personal_message(self) -> str:
        """Generate personal message HTML"""
        intro = self.data.get('intro', {})
        email_metadata = self.data.get('email_metadata', {})
        recipient_name = email_metadata.get('recipientName', intro.get('recipientName', ''))
        company_name =  email_metadata.get('companyName', intro.get('companyName', 'Company'))
        specific_area = email_metadata.get('specificArea', intro.get('specificArea', 'specific area'))
        expertise = email_metadata.get('expertise', intro.get('expertise', 'your expertise'))
        customMessage = email_metadata.get('customMessage', "")
        
        replacements = {
            '[Recipient Name]': f"<b>{recipient_name}</b>",
            '[Company Name]': f"<b>{company_name}</b>",
            '[specific area]': f"<b>{specific_area}</b>",
            '[your expertise]': f"<b>{expertise}</b>"
        }
        
        if customMessage != "":
            for placeholder, value in replacements.items():
                customMessage = customMessage.replace(placeholder, value)
        

        
        message_html = f''' 
        <p style="margin: 0 0 12px 0; font-size: 15px; line-height: 1.6; color: #1f2937;">
            {customMessage}
        </p>
        <p style="margin: 12px 0 0 0; font-size: 15px; line-height: 1.6; color: #1f2937;">
            Rather than a lengthy email, here's a quick snapshot of what I've been working on.
        </p>
        '''
        return message_html
    
    def generate(self) -> str:
        """Generate complete HTML template"""
        personal = self.data.get('personal', {})
        intro = self.data.get('intro', {})
        email_metadata = self.data.get('email_metadata', {})
        featured = self.data.get('featured', [])
        cta = self.data.get('cta', {})
        
        header_html = self._build_header_html()
        metrics_html = self._build_metrics_html()
        experience_html = self._build_experience_html()
        stack_html = self._build_stack_html()
        analytics_pixel = self._build_analytics_pixel()
        personal_message_html = self._build_personal_message()
        phone = personal.get('phone', [])
        contact_link = [f'<a style="text-decoration: none; color: inherit;" href="tel:{c}">{c}</a>' for c in phone]
        final_contact = ' • '.join(contact_link)

        # Build tracked links
        featured_links = [f.get('link', '#') for f in featured]
        linkedin_url = personal.get('linkedin', '#')
        github_url = personal.get('github', '#')
        portfolio_url = personal.get('portfolio', '#')
        
        linkedin_tracked = self._build_click_tracked_link(linkedin_url, 'linkedin') if linkedin_url != '#' else '#'
        github_tracked = self._build_click_tracked_link(github_url, 'github') if github_url != '#' else '#'
        portfolio_tracked = self._build_click_tracked_link(portfolio_url, 'portfolio') if portfolio_url != '#' else '#'
        email_tracked = self._build_click_tracked_link(f"mailto:{personal.get('email', '')}", 'email') if personal.get('email', '') else '#'

        # Extract styles
        body_style = self.BASE_STYLE['body']
        container_style = self.BASE_STYLE['container']
        header_style = self.BASE_STYLE['header']
        section_style = self.BASE_STYLE['section']
        
        # Use format instead of f-string to avoid backslash issues
        html = """<!DOCTYPE html>
        <html lang="en">
            <head>
                <meta charset="UTF-8">
                <meta name="viewport" content="width=device-width, initial-scale=1.0">
                <title>{name} - Resume</title>
                <link rel="icon" type="image/x-icon" href="https://drive.google.com/thumbnail?id=1zLkZ-mSluLcTurCO2GAZ6cFyHYZKeb2g&sz=w48" />
            </head>
            <body style="{body_style}">

            <!-- Main Container -->
            <div style="{container_style}"> 
                
                <!-- Minimal Header --> 
                <div style="{header_style}">
                    {header_html}
                </div>

                <!-- Personal Message -->
                <div style="{section_style} background: #fafbfc;">
                    {personal_message_html}
                </div>

                <!-- Key Metric Cards -->
                <div style="{section_style}">
                    {metrics_html}
                </div>

                <!-- Work Experience -->
                <div style="{section_style} background: #fafbfc; border-top: 1px solid #e5e7eb;">
                    <h2 style="margin: 0 0 20px 0; font-size: 14px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.5px; color: #1f2937;">Professional Experience</h2>
                    {experience_html}
                </div>

                <!-- Tech Stack -->
                <div style="{section_style}">
                    <h2 style="margin: 0 0 16px 0; font-size: 14px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.5px; color: #1f2937;">Stack</h2>
                    <div>
                        {stack_html}
                    </div>
                </div>

                <!-- Featured Work -->
                <div style="{section_style} background: #fafbfc; border-top: 1px solid #e5e7eb;">
                    <h2 style="margin: 0 0 16px 0; font-size: 14px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.5px; color: #1f2937;">Featured Work</h2>
                    {featured_work_html}
                </div>

                

                <!-- CTA Section -->
                <div style="{section_style} text-align: center; border-top: 1px solid #e5e7eb;">
                    <p style="margin: 0 0 16px 0; font-size: 14px; color: #1f2937;">
                        {headline}
                    </p>
                    <a href="mailto:{email}" style="display: inline-block; padding: 11px 28px; background: #000; color: #fff; text-decoration: none; border-radius: 6px; font-size: 13px; font-weight: 600; border: 1px solid #000;">{button_text}</a>
                    <p style="margin: 16px 0 0 0; font-size: 12px; color: #6b7280;">
                        {linkedin}
                        {github} 
                        {portfolio}
                    </p>
                </div>

                <!-- Footer -->
                <div style="{section_style} background: #f9fafb; border-top: 1px solid #e5e7eb; text-align: center; font-size: 11px; color: #9ca3af;">
                    <p style="margin: 0;">
                        {name} • {city} • {final_contact}
                    </p>
                    <p style="margin: 0;">
                        Want to make same email templates? Contact <a href="{email_tracked}" style="color: inherit; text-decoration: none;">{email}</a>
                    </p>
                </div>

            </div>

            <!-- Analytics Tracking Pixel -->
            {analytics_pixel}

            </body>
        </html>""".format(
            body_style=body_style,
            container_style=container_style,
            header_style=header_style,
            header_html=header_html,
            section_style=section_style,
            personal_message_html = personal_message_html,
            metrics_html=metrics_html,
            experience_html=experience_html,
            stack_html=stack_html,
            featured_work_html=self._build_featured_work_html(),
            headline=cta.get('headline', "Let's connect!"),
            email=personal.get('email', 'contact@example.com'),
            button_text=cta.get('buttonText', 'Get in Touch'),
            linkedin = f'<a href="{linkedin_tracked}" style="color: #4f46e5; text-decoration: none;"><img src="https://pngimg.com/uploads/linkedIn/linkedIn_PNG2.png" width="45" alt="LinkedIn"></a>' if linkedin_url != '#' else '',
            github = f'<a href="{github_tracked}" style="color: #4f46e5; text-decoration: none; margin-left: 10px;"><img src="https://pngimg.com/uploads/github/github_PNG40.png" width="50" alt="GitHub"></a>' if github_url != '#' else '',
            portfolio = f'<a href="{portfolio_tracked}" style="color: #4f46e5; text-decoration: none; margin-left: 10px;">Portfolio</a>' if portfolio_url != '#' else '',
            city=personal.get('city', 'City'),
            final_contact=final_contact,
            phone=personal.get('phone', 'Phone'),
            analytics_pixel=analytics_pixel,
            email_tracked=email_tracked,
            name=personal.get('name', 'Your Name')
        )
        
        return html
