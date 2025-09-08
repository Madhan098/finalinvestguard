from app import app, db
from models import User, OAuth, FraudAlert, Advisor, NetworkConnection, UserReport, AnalysisHistory, AIGuardian, GuardianAlert
import os

def migrate_database():
    """Migrate database to new schema with password authentication"""
    with app.app_context():
        print("Starting database migration...")

        # Drop all tables to recreate with new schema
        print("Dropping existing tables...")
        db.drop_all()

        # Create all tables with new schema
        print("Creating tables with new schema...")
        db.create_all()

        # Initialize sample data
        print("Initializing sample data...")
        from models import init_sample_data
        init_sample_data()
        print("Sample data initialized!")

        # Initialize AI Guardian sample data
        # Create sample guardian data for existing users
        users = User.query.all()
        for user in users[:2]:  # Only for first 2 users
            existing_guardian = AIGuardian.query.filter_by(user_id=user.id).first()
            if not existing_guardian:
                guardian = AIGuardian(
                    user_id=user.id,
                    is_active=False,
                    threats_blocked_today=3,
                    total_protection_days=15
                )
                db.session.add(guardian)

        db.session.commit()
        print("AI Guardian sample data initialized!")

if __name__ == '__main__':
    migrate_database()