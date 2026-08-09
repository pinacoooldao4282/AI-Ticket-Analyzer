import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db
from app.models.ticket import TicketStatus, TicketPriority, TicketCategory

# Use in-memory SQLite database with StaticPool for fast, thread-safe isolated tests
TEST_DB_URL = "sqlite:///:memory:"
engine = create_engine(
    TEST_DB_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(autouse=True)
def setup_test_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

client = TestClient(app)

def test_create_ticket_with_auto_ai_analysis():
    payload = {
        "title": "Critical server outage and memory crash",
        "description": "Production database connection timing out with 500 error asap emergency.",
        "auto_analyze": True
    }
    response = client.post("/api/v1/tickets", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["id"] is not None
    assert data["title"] == payload["title"]
    assert data["category"] == TicketCategory.TECHNICAL
    assert data["priority"] in [TicketPriority.URGENT, TicketPriority.HIGH]
    assert data["ai_summary"] is not None
    assert data["ai_suggested_response"] is not None

def test_get_tickets_and_filtering():
    client.post("/api/v1/tickets", json={
        "title": "Billing overcharge issue",
        "description": "Please refund duplicate charge on credit card card receipt invoice.",
        "auto_analyze": True
    })
    client.post("/api/v1/tickets", json={
        "title": "Cosmetic typo on homepage",
        "description": "Minor spelling mistake in footer section whenever you fix.",
        "auto_analyze": True
    })

    res_all = client.get("/api/v1/tickets")
    assert res_all.status_code == 200
    assert len(res_all.json()) == 2

    res_billing = client.get("/api/v1/tickets?category=Billing")
    assert res_billing.status_code == 200
    assert len(res_billing.json()) == 1
    assert res_billing.json()[0]["category"] == "Billing"

def test_get_ticket_by_id_and_not_found():
    res = client.post("/api/v1/tickets", json={
        "title": "Login page error",
        "description": "Users cannot log into their account due to invalid auth token."
    })
    ticket_id = res.json()["id"]

    res_get = client.get(f"/api/v1/tickets/{ticket_id}")
    assert res_get.status_code == 200
    assert res_get.json()["id"] == ticket_id

    res_404 = client.get("/api/v1/tickets/999999")
    assert res_404.status_code == 404

def test_update_ticket():
    res = client.post("/api/v1/tickets", json={
        "title": "Slow page loading times",
        "description": "Dashboard takes 10 seconds to respond."
    })
    ticket_id = res.json()["id"]

    update_payload = {
        "status": "In Progress",
        "priority": "High"
    }
    res_update = client.put(f"/api/v1/tickets/{ticket_id}", json=update_payload)
    assert res_update.status_code == 200
    updated_data = res_update.json()
    assert updated_data["status"] == "In Progress"
    assert updated_data["priority"] == "High"

def test_delete_ticket():
    res = client.post("/api/v1/tickets", json={
        "title": "Temporary ticket to delete",
        "description": "This ticket will be deleted immediately."
    })
    ticket_id = res.json()["id"]

    res_delete = client.delete(f"/api/v1/tickets/{ticket_id}")
    assert res_delete.status_code == 204

    res_get = client.get(f"/api/v1/tickets/{ticket_id}")
    assert res_get.status_code == 404

def test_stats_summary_endpoint():
    client.post("/api/v1/tickets", json={
        "title": "Database error",
        "description": "Production database connection timeout server fail emergency",
        "auto_analyze": True
    })

    res = client.get("/api/v1/tickets/stats/summary")
    assert res.status_code == 200
    data = res.json()
    assert data["total_tickets"] == 1
    assert data["analyzed_count"] == 1
    assert "priority_counts" in data
    assert "category_counts" in data
