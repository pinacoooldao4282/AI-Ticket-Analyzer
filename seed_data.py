"""
Seed script to populate SQLite database with realistic sample support tickets.
Run this script via: python seed_data.py
"""
import sys
import os
from datetime import datetime, timezone

# Ensure project root is in pythonpath
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionLocal, init_db
from app.models.ticket import Ticket, TicketStatus, TicketPriority, TicketCategory
from app.services.ai_service import ai_analyzer
from app.logger import logger

SAMPLE_TICKETS = [
    {
        "title": "Database connection pool timeout in production cluster during peak load",
        "description": "Our PostgreSQL database pool max limit is being reached every day at 14:00 UTC. Applications are throwing HTTP 500 exceptions with 'SQLAlchemy connection pool timeout'. We need urgent assistance to scale pool settings or optimize queries.",
        "status": TicketStatus.OPEN
    },
    {
        "title": "Double charge on annual subscription invoice #INV-9824",
        "description": "I was billed twice on my credit card ending in 4242 for the annual Pro subscription tier on August 1st. Please refund the duplicate transaction of $299.00 and update my receipt.",
        "status": TicketStatus.OPEN
    },
    {
        "title": "Feature Request: Add dark mode toggle to dashboard settings",
        "description": "Our team works primarily during night shifts, and the bright white interface is causing eye strain. It would be great to add an automatic dark theme mode option in the user profile settings.",
        "status": TicketStatus.IN_PROGRESS
    },
    {
        "title": "Password reset email link throws 404 Not Found error",
        "description": "When clicking on the reset password link received in my email inbox, the browser redirects to a 404 page error. Users cannot regain access to their accounts.",
        "status": TicketStatus.OPEN
    },
    {
        "title": "Cosmetic typo in landing page footer section",
        "description": "There is a small spelling mistake in the copyright notice at the bottom of the homepage ('Copryight' instead of 'Copyright'). Low priority whenever you update the page.",
        "status": TicketStatus.RESOLVED
    }
]

def seed_database():
    """Seed the database with sample tickets and trigger AI analysis."""
    logger.info("Initializing database for seeding...")
    init_db()

    db = SessionLocal()
    try:
        existing_count = db.query(Ticket).count()
        if existing_count > 0:
            logger.info(f"Database already contains {existing_count} tickets. Skipping seed.")
            return

        logger.info("Seeding sample tickets...")
        for data in SAMPLE_TICKETS:
            # Run AI analysis on each ticket
            analysis = ai_analyzer.analyze_ticket(data["title"], data["description"])

            ticket = Ticket(
                title=data["title"],
                description=data["description"],
                status=data["status"],
                priority=analysis.suggested_priority,
                category=analysis.suggested_category,
                ai_summary=analysis.summary,
                ai_suggested_response=analysis.suggested_response,
                ai_analyzed_at=datetime.now(timezone.utc)
            )
            db.add(ticket)

        db.commit()
        logger.info("Successfully seeded 5 sample support tickets with AI analysis!")

    except Exception as e:
        logger.error(f"Error seeding database: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
