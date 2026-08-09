from sqlalchemy.orm import Session
from sqlalchemy import or_, func
from typing import List, Optional, Tuple
from datetime import datetime, timezone

from app.models.ticket import Ticket, TicketStatus, TicketPriority, TicketCategory
from app.schemas.ticket import TicketCreate, TicketUpdate, TicketStatsSummary, TicketFilterParams
from app.services.ai_service import ai_analyzer
from app.logger import logger

class TicketService:
    """Service encapsulating database transactions and business logic for Tickets."""

    @staticmethod
    def create_ticket(db: Session, ticket_in: TicketCreate) -> Ticket:
        """Create a new ticket and optionally run automatic AI analysis."""
        logger.info(f"Creating new ticket: {ticket_in.title}")

        ticket = Ticket(
            title=ticket_in.title,
            description=ticket_in.description,
            status=ticket_in.status or TicketStatus.OPEN,
            priority=ticket_in.priority or TicketPriority.MEDIUM,
            category=ticket_in.category or TicketCategory.GENERAL,
        )

        if ticket_in.auto_analyze:
            analysis = ai_analyzer.analyze_ticket(ticket.title, ticket.description)
            ticket.category = analysis.suggested_category
            ticket.priority = analysis.suggested_priority
            ticket.ai_summary = analysis.summary
            ticket.ai_suggested_response = analysis.suggested_response
            ticket.ai_analyzed_at = datetime.now(timezone.utc)

        db.add(ticket)
        db.commit()
        db.refresh(ticket)
        return ticket

    @staticmethod
    def get_ticket_by_id(db: Session, ticket_id: int) -> Optional[Ticket]:
        """Fetch ticket by primary key ID."""
        return db.query(Ticket).filter(Ticket.id == ticket_id).first()

    @staticmethod
    def get_tickets(db: Session, filters: TicketFilterParams) -> Tuple[List[Ticket], int]:
        """Retrieve paginated tickets matching optional status, priority, category, or search filters."""
        query = db.query(Ticket)

        if filters.status:
            query = query.filter(Ticket.status == filters.status)
        if filters.priority:
            query = query.filter(Ticket.priority == filters.priority)
        if filters.category:
            query = query.filter(Ticket.category == filters.category)
        if filters.search:
            search_term = f"%{filters.search}%"
            query = query.filter(
                or_(
                    Ticket.title.ilike(search_term),
                    Ticket.description.ilike(search_term)
                )
            )

        total_count = query.count()
        tickets = query.order_by(Ticket.created_at.desc()).offset(filters.skip).limit(filters.limit).all()
        return tickets, total_count

    @staticmethod
    def update_ticket(db: Session, ticket_id: int, ticket_in: TicketUpdate) -> Optional[Ticket]:
        """Update existing ticket attributes."""
        ticket = TicketService.get_ticket_by_id(db, ticket_id)
        if not ticket:
            return None

        update_data = ticket_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(ticket, field, value)

        ticket.updated_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(ticket)
        return ticket

    @staticmethod
    def delete_ticket(db: Session, ticket_id: int) -> bool:
        """Delete ticket by ID."""
        ticket = TicketService.get_ticket_by_id(db, ticket_id)
        if not ticket:
            return False

        db.delete(ticket)
        db.commit()
        return True

    @staticmethod
    def analyze_existing_ticket(db: Session, ticket_id: int) -> Optional[Ticket]:
        """Run or re-run AI analysis on an existing ticket and update fields."""
        ticket = TicketService.get_ticket_by_id(db, ticket_id)
        if not ticket:
            return None

        analysis = ai_analyzer.analyze_ticket(ticket.title, ticket.description)
        ticket.category = analysis.suggested_category
        ticket.priority = analysis.suggested_priority
        ticket.ai_summary = analysis.summary
        ticket.ai_suggested_response = analysis.suggested_response
        ticket.ai_analyzed_at = datetime.now(timezone.utc)

        db.commit()
        db.refresh(ticket)
        return ticket

    @staticmethod
    def get_stats_summary(db: Session) -> TicketStatsSummary:
        """Calculate aggregate analytics summary."""
        total = db.query(Ticket).count()
        
        # Status counts
        status_counts = dict(
            db.query(Ticket.status, func.count(Ticket.id)).group_by(Ticket.status).all()
        )
        
        # Priority counts
        priority_counts = dict(
            db.query(Ticket.priority, func.count(Ticket.id)).group_by(Ticket.priority).all()
        )
        
        # Category counts
        category_counts = dict(
            db.query(Ticket.category, func.count(Ticket.id)).group_by(Ticket.category).all()
        )

        analyzed_count = db.query(Ticket).filter(Ticket.ai_analyzed_at.isnot(None)).count()

        return TicketStatsSummary(
            total_tickets=total,
            open_tickets=status_counts.get(TicketStatus.OPEN, 0),
            in_progress_tickets=status_counts.get(TicketStatus.IN_PROGRESS, 0),
            resolved_tickets=status_counts.get(TicketStatus.RESOLVED, 0),
            closed_tickets=status_counts.get(TicketStatus.CLOSED, 0),
            priority_counts={p.value: priority_counts.get(p, 0) for p in TicketPriority},
            category_counts={c.value: category_counts.get(c, 0) for c in TicketCategory},
            analyzed_count=analyzed_count
        )
