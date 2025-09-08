
from email_service import EmailService
from app import db
from datetime import datetime, timedelta
import random
import json

class AIGuardianService:
    def __init__(self):
        self.email_service = EmailService()
        
    def activate_guardian(self, user_id):
        """Activate AI Guardian for a user"""
        from models import AIGuardian, GuardianAlert, User, FraudAlert
        guardian = AIGuardian.query.filter_by(user_id=user_id).first()
        
        if not guardian:
            guardian = AIGuardian(
                user_id=user_id,
                is_active=True,
                activated_at=datetime.utcnow(),
                total_protection_days=1
            )
            db.session.add(guardian)
        else:
            guardian.is_active = True
            guardian.activated_at = datetime.utcnow()
            
        db.session.commit()
        return guardian
    
    def deactivate_guardian(self, user_id):
        """Deactivate AI Guardian for a user"""
        guardian = AIGuardian.query.filter_by(user_id=user_id).first()
        if guardian:
            guardian.is_active = False
            db.session.commit()
        return guardian
    
    def get_guardian_status(self, user_id):
        """Get AI Guardian status for a user"""
        guardian = AIGuardian.query.filter_by(user_id=user_id).first()
        if not guardian:
            return {
                'is_active': False,
                'threats_blocked_today': 0,
                'total_protection_days': 0,
                'last_alert': None
            }
        
        # Calculate protection days
        if guardian.activated_at:
            days_active = (datetime.utcnow() - guardian.activated_at).days + 1
            guardian.total_protection_days = max(days_active, guardian.total_protection_days)
            db.session.commit()
        
        last_alert = GuardianAlert.query.filter_by(user_id=user_id).order_by(GuardianAlert.created_at.desc()).first()
        
        return {
            'is_active': guardian.is_active,
            'threats_blocked_today': guardian.threats_blocked_today,
            'total_protection_days': guardian.total_protection_days,
            'last_alert': last_alert.created_at if last_alert else None
        }
    
    def simulate_threat_detection(self, user_id):
        """Simulate threat detection for demo purposes"""
        if not self.is_guardian_active(user_id):
            return None
            
        # Simulate various types of threats
        threat_scenarios = [
            {
                'type': 'suspicious_offer',
                'title': 'Guaranteed Returns Investment Scam',
                'description': 'Detected suspicious WhatsApp message promising 50% returns in 30 days from unverified source (+91-9999888777)',
                'risk_level': 'High',
                'recommendation': 'Do not respond to this message. Block the number and report to SEBI if contacted directly.'
            },
            {
                'type': 'fake_advisor',
                'title': 'Fake SEBI Advisor Detection',
                'description': 'Someone claiming to be SEBI advisor with license INA999999999 tried to contact you. This license number does not exist.',
                'risk_level': 'Critical',
                'recommendation': 'Never share your banking details. Verify all advisor credentials through SEBI official website before proceeding.'
            },
            {
                'type': 'pump_dump',
                'title': 'Pump & Dump Scheme Alert',
                'description': 'Detected coordinated promotion of penny stock ABC Ltd in multiple social media groups targeting retail investors.',
                'risk_level': 'High',
                'recommendation': 'Avoid investing in heavily promoted penny stocks. Research company fundamentals before investing.'
            },
            {
                'type': 'social_media_targeting',
                'title': 'Social Media Investment Scam',
                'description': 'Found Instagram posts targeting investors with fake celebrity endorsements for crypto trading platform.',
                'risk_level': 'Medium',
                'recommendation': 'Be skeptical of celebrity endorsements for investments. Verify platforms through official regulatory channels.'
            },
            {
                'type': 'phishing_attempt',
                'title': 'SEBI Phishing Email Detected',
                'description': 'Fraudulent email claiming to be from SEBI asking for bank account verification has been detected in circulation.',
                'risk_level': 'Critical',
                'recommendation': 'SEBI never asks for personal banking details via email. Report phishing attempts to cyber crime authorities.'
            }
        ]
        
        # Randomly select a threat scenario
        threat = random.choice(threat_scenarios)
        
        # Create alert in database
        alert = GuardianAlert(
            user_id=user_id,
            alert_type=threat['type'],
            risk_level=threat['risk_level'],
            title=threat['title'],
            description=threat['description'],
            recommendation=threat['recommendation']
        )
        db.session.add(alert)
        
        # Update guardian stats
        guardian = AIGuardian.query.filter_by(user_id=user_id).first()
        if guardian:
            guardian.threats_blocked_today += 1
            guardian.last_alert_sent = datetime.utcnow()
        
        db.session.commit()
        
        # Send email alert
        user = User.query.get(user_id)
        if user and guardian.email_alerts_enabled:
            self.email_service.send_guardian_alert(
                user.email,
                user.first_name or 'Investor',
                {
                    'title': threat['title'],
                    'description': threat['description'],
                    'risk_level': threat['risk_level'],
                    'recommendation': threat['recommendation']
                }
            )
            alert.email_sent = True
            db.session.commit()
        
        return alert
    
    def is_guardian_active(self, user_id):
        """Check if AI Guardian is active for user"""
        guardian = AIGuardian.query.filter_by(user_id=user_id).first()
        return guardian and guardian.is_active
    
    def get_recent_alerts(self, user_id, limit=5):
        """Get recent alerts for user"""
        return GuardianAlert.query.filter_by(user_id=user_id).order_by(GuardianAlert.created_at.desc()).limit(limit).all()
    
    def send_weekly_report(self, user_id):
        """Send weekly protection report"""
        guardian = AIGuardian.query.filter_by(user_id=user_id).first()
        user = User.query.get(user_id)
        
        if not guardian or not user:
            return False
        
        # Calculate stats for the week
        week_ago = datetime.utcnow() - timedelta(days=7)
        weekly_alerts = GuardianAlert.query.filter(
            GuardianAlert.user_id == user_id,
            GuardianAlert.created_at >= week_ago
        ).count()
        
        report_data = {
            'threats_blocked': weekly_alerts,
            'alerts_sent': weekly_alerts,
            'protection_days': guardian.total_protection_days,
            'guardian_active': guardian.is_active
        }
        
        return self.email_service.send_weekly_report(
            user.email,
            user.first_name or 'Investor',
            report_data
        )

# Global service instance
ai_guardian_service = AIGuardianService()
