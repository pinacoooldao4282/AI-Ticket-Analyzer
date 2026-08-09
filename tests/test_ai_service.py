import pytest
from app.services.ai_service import AITicketAnalyzer
from app.models.ticket import TicketPriority, TicketCategory

@pytest.fixture
def analyzer():
    return AITicketAnalyzer()

def test_detect_technical_urgent_ticket(analyzer):
    title = "Database server down with 500 internal server error crash"
    description = "Critical outage! The database cluster is failing with connection pool timeout and stacktrace exceptions asap."
    
    result = analyzer.analyze_ticket(title, description)
    
    assert result.suggested_category == TicketCategory.TECHNICAL
    assert result.suggested_priority in [TicketPriority.URGENT, TicketPriority.HIGH]
    assert len(result.summary) > 0
    assert "Technical Support" in result.suggested_response or "engineering" in result.suggested_response.lower()

def test_detect_billing_ticket(analyzer):
    title = "Incorrect charge on subscription invoice"
    description = "I noticed an extra refund payment charge on my credit card receipt for plan renewal."
    
    result = analyzer.analyze_ticket(title, description)
    
    assert result.suggested_category == TicketCategory.BILLING
    assert "Billing" in result.suggested_response or "finance" in result.suggested_response.lower()

def test_detect_feature_request_ticket(analyzer):
    title = "Feature request: Export logs to CSV"
    description = "It would be great to add an option to export our audit trail to CSV format for reporting."
    
    result = analyzer.analyze_ticket(title, description)
    
    assert result.suggested_category == TicketCategory.FEATURE_REQUEST
    assert "feature request" in result.suggested_response.lower() or "roadmap" in result.suggested_response.lower()

def test_summary_generation(analyzer):
    title = "Cannot change avatar in settings"
    description = "When uploading a png file under 1MB, the avatar picture fails to save and reverts to default."
    
    result = analyzer.analyze_ticket(title, description)
    
    assert title in result.summary or "avatar" in result.summary.lower()
