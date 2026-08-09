from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app.models.ticket import TicketStatus, TicketPriority, TicketCategory
from app.schemas.ticket import (
    TicketCreate,
    TicketUpdate,
    TicketResponse,
    TicketStatsSummary,
    TicketFilterParams
)
from app.services.ticket_service import TicketService
from app.logger import logger

router = APIRouter(prefix="/api/v1/tickets", tags=["Tickets"])

@router.post("", response_model=TicketResponse, status_code=status.HTTP_201_CREATED)
def create_ticket(ticket_in: TicketCreate, db: Session = Depends(get_db)):
    """
    Create a new support ticket.
    If `auto_analyze` is true (default), AI will automatically analyze the ticket title/description
    to suggest category, priority, summary, and response.
    """
    return TicketService.create_ticket(db, ticket_in)

@router.get("", response_model=List[TicketResponse])
def list_tickets(
    status: Optional[TicketStatus] = Query(None, description="Filter by status"),
    priority: Optional[TicketPriority] = Query(None, description="Filter by priority"),
    category: Optional[TicketCategory] = Query(None, description="Filter by category"),
    search: Optional[str] = Query(None, description="Search term in title or description"),
    skip: int = Query(0, ge=0, description="Offset pagination"),
    limit: int = Query(100, ge=1, le=500, description="Page limit"),
    db: Session = Depends(get_db)
):
    """
    List tickets with optional filtering, search, and pagination.
    """
    filters = TicketFilterParams(
        status=status,
        priority=priority,
        category=category,
        search=search,
        skip=skip,
        limit=limit
    )
    tickets, _ = TicketService.get_tickets(db, filters)
    return tickets

@router.get("/stats/summary", response_model=TicketStatsSummary)
def get_stats_summary(db: Session = Depends(get_db)):
    """
    Get aggregated analytical summary of ticket statistics.
    """
    return TicketService.get_stats_summary(db)

@router.get("/{ticket_id}", response_model=TicketResponse)
def get_ticket(ticket_id: int, db: Session = Depends(get_db)):
    """
    Retrieve a specific ticket by ID.
    """
    ticket = TicketService.get_ticket_by_id(db, ticket_id)
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Ticket with ID {ticket_id} not found."
        )
    return ticket

@router.put("/{ticket_id}", response_model=TicketResponse)
def update_ticket(ticket_id: int, ticket_in: TicketUpdate, db: Session = Depends(get_db)):
    """
    Update ticket attributes (status, priority, category, title, description, or AI output).
    """
    updated_ticket = TicketService.update_ticket(db, ticket_id, ticket_in)
    if not updated_ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Ticket with ID {ticket_id} not found."
        )
    return updated_ticket

@router.delete("/{ticket_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_ticket(ticket_id: int, db: Session = Depends(get_db)):
    """
    Delete a ticket by ID.
    """
    success = TicketService.delete_ticket(db, ticket_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Ticket with ID {ticket_id} not found."
        )
    return None

@router.post("/{ticket_id}/analyze", response_model=TicketResponse)
def analyze_ticket(ticket_id: int, db: Session = Depends(get_db)):
    """
    Trigger or re-run AI analysis on an existing ticket.
    Updates suggested category, priority, short summary, and suggested response.
    """
    ticket = TicketService.analyze_existing_ticket(db, ticket_id)
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Ticket with ID {ticket_id} not found."
        )
    return ticket
