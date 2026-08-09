from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List, Dict
from datetime import datetime
from app.models.ticket import TicketStatus, TicketPriority, TicketCategory

class TicketBase(BaseModel):
    """Base Pydantic schema for ticket attributes."""
    title: str = Field(..., min_length=3, max_length=200, json_schema_extra={"example": "Database connection timing out under heavy load"})
    description: str = Field(..., min_length=10, json_schema_extra={"example": "Our production postgres instance is throwing connection pool errors during peak hours."})
    status: Optional[TicketStatus] = Field(default=TicketStatus.OPEN)
    priority: Optional[TicketPriority] = Field(default=TicketPriority.MEDIUM)
    category: Optional[TicketCategory] = Field(default=TicketCategory.GENERAL)

class TicketCreate(TicketBase):
    """Schema for creating a ticket."""
    auto_analyze: bool = Field(default=True, description="Automatically run AI analysis upon ticket creation")

class TicketUpdate(BaseModel):
    """Schema for updating a ticket (all fields optional)."""
    title: Optional[str] = Field(default=None, min_length=3, max_length=200)
    description: Optional[str] = Field(default=None, min_length=10)
    status: Optional[TicketStatus] = None
    priority: Optional[TicketPriority] = None
    category: Optional[TicketCategory] = None
    ai_summary: Optional[str] = None
    ai_suggested_response: Optional[str] = None

class AIAnalysisResult(BaseModel):
    """Schema representing AI analysis suggestions."""
    suggested_category: TicketCategory
    suggested_priority: TicketPriority
    summary: str
    suggested_response: str
    confidence_score: float = Field(default=0.95, ge=0.0, le=1.0)
    key_phrases: List[str] = Field(default_factory=list)

class TicketResponse(TicketBase):
    """Schema for returning ticket data in API responses."""
    id: int
    created_at: datetime
    updated_at: datetime
    ai_summary: Optional[str] = None
    ai_suggested_response: Optional[str] = None
    ai_analyzed_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)

class TicketStatsSummary(BaseModel):
    """Schema for aggregate analytical metrics."""
    total_tickets: int
    open_tickets: int
    in_progress_tickets: int
    resolved_tickets: int
    closed_tickets: int
    priority_counts: Dict[str, int]
    category_counts: Dict[str, int]
    analyzed_count: int

class TicketFilterParams(BaseModel):
    """Query parameter schema for listing tickets."""
    status: Optional[TicketStatus] = None
    priority: Optional[TicketPriority] = None
    category: Optional[TicketCategory] = None
    search: Optional[str] = None
    skip: int = Field(default=0, ge=0)
    limit: int = Field(default=100, ge=1, le=500)
