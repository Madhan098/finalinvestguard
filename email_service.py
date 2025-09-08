
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import os

class EmailService:
    def __init__(self):
        # For demo purposes, we'll use console logging
        # In production, configure SMTP settings
        self.smtp_server = os.environ.get('SMTP_SERVER', 'smtp.gmail.com')
        self.smtp_port = int(os.environ.get('SMTP_PORT', '587'))
        self.smtp_username = os.environ.get('SMTP_USERNAME', '')
        self.smtp_password = os.environ.get('SMTP_PASSWORD', '')
        
    def send_guardian_alert(self, user_email, user_name, alert_data):
        """Send AI Guardian alert email to user"""
        subject = f"🚨 AI Guardian Alert - {alert_data['title']}"
        
        # Create email content
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 0; padding: 20px; background-color: #f5f5f5; }}
                .container {{ max-width: 600px; margin: 0 auto; background-color: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
                .header {{ text-align: center; margin-bottom: 30px; }}
                .alert-box {{ background-color: #fff3cd; border: 1px solid #ffeaa7; padding: 20px; border-radius: 5px; margin: 20px 0; }}
                .critical {{ background-color: #f8d7da; border-color: #f5c6cb; }}
                .high {{ background-color: #fff3cd; border-color: #ffeaa7; }}
                .medium {{ background-color: #d1ecf1; border-color: #b8daff; }}
                .low {{ background-color: #d4edda; border-color: #c3e6cb; }}
                .footer {{ margin-top: 30px; padding-top: 20px; border-top: 1px solid #eee; color: #666; font-size: 14px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🛡️ InvestGuard AI Guardian</h1>
                    <p>24/7 Investment Protection Service</p>
                </div>
                
                <p>Hi <strong>{user_name}</strong>,</p>
                
                <p>Your AI Guardian has detected potential fraudulent activity:</p>
                
                <div class="alert-box {alert_data['risk_level'].lower()}">
                    <h3>🚨 ALERT: {alert_data['title']}</h3>
                    <p><strong>RISK LEVEL:</strong> {alert_data['risk_level']}</p>
                    <p><strong>DETAILS:</strong> {alert_data['description']}</p>
                    <p><strong>RECOMMENDATION:</strong> {alert_data['recommendation']}</p>
                </div>
                
                <p><strong>Immediate Actions to Take:</strong></p>
                <ul>
                    <li>❌ Do not proceed with any investment mentioned in this alert</li>
                    <li>🔍 Verify any advisor credentials through SEBI's official website</li>
                    <li>📞 Report suspicious activity to SEBI if you've been contacted</li>
                    <li>🛡️ Your AI Guardian continues monitoring for threats</li>
                </ul>
                
                <div class="footer">
                    <p><strong>Your AI Guardian is actively protecting you 24/7.</strong></p>
                    <p>Alert sent on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                    <p>Stay safe and invest wisely!</p>
                    <p><em>InvestGuard AI Team</em></p>
                </div>
            </div>
        </body>
        </html>
        """
        
        # For demo purposes, log to console
        # In production, send actual email
        print(f"📧 EMAIL ALERT SENT TO: {user_email}")
        print(f"📧 SUBJECT: {subject}")
        print(f"📧 CONTENT: Alert about {alert_data['title']} - Risk Level: {alert_data['risk_level']}")
        print("="*80)
        
        return True
    
    def send_weekly_report(self, user_email, user_name, report_data):
        """Send weekly AI Guardian status report"""
        subject = "📊 Your Weekly AI Guardian Protection Report"
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 0; padding: 20px; background-color: #f5f5f5; }}
                .container {{ max-width: 600px; margin: 0 auto; background-color: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
                .header {{ text-align: center; margin-bottom: 30px; }}
                .stats {{ display: grid; grid-template-columns: 1fr 1fr; gap: 15px; margin: 20px 0; }}
                .stat-box {{ background-color: #f8f9fa; padding: 15px; border-radius: 5px; text-align: center; }}
                .footer {{ margin-top: 30px; padding-top: 20px; border-top: 1px solid #eee; color: #666; font-size: 14px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🛡️ Weekly Protection Report</h1>
                    <p>Your AI Guardian Summary</p>
                </div>
                
                <p>Hi <strong>{user_name}</strong>,</p>
                
                <p>Here's your weekly AI Guardian protection summary:</p>
                
                <div class="stats">
                    <div class="stat-box">
                        <h3>{report_data['threats_blocked']}</h3>
                        <p>Threats Blocked</p>
                    </div>
                    <div class="stat-box">
                        <h3>{report_data['alerts_sent']}</h3>
                        <p>Alerts Sent</p>
                    </div>
                    <div class="stat-box">
                        <h3>{report_data['protection_days']}</h3>
                        <p>Protection Days</p>
                    </div>
                    <div class="stat-box">
                        <h3>🟢 Active</h3>
                        <p>Guardian Status</p>
                    </div>
                </div>
                
                <p><strong>Recent Activity:</strong></p>
                <ul>
                    <li>✅ Monitoring social media for threats targeting you</li>
                    <li>✅ Scanning for fake advisor approaches</li>
                    <li>✅ Watching for pump-and-dump schemes</li>
                    <li>✅ Protecting your investment interests 24/7</li>
                </ul>
                
                <div class="footer">
                    <p><strong>Your AI Guardian continues to protect you.</strong></p>
                    <p>Report generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                    <p>Stay safe and invest wisely!</p>
                    <p><em>InvestGuard AI Team</em></p>
                </div>
            </div>
        </body>
        </html>
        """
        
        # For demo purposes, log to console
        print(f"📊 WEEKLY REPORT SENT TO: {user_email}")
        print(f"📊 THREATS BLOCKED: {report_data['threats_blocked']}")
        print("="*80)
        
        return True
