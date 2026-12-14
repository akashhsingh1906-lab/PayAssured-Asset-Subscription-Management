from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_reports_database():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["database"] == "connected"

def test_dashboard_shape():
    response = client.get("/api/dashboard")
    assert response.status_code == 200
    assert {"total_assets", "assigned_assets", "employees", "subscriptions", "monthly_spend"} <= set(response.json())

def test_assignment_rejects_unknown_employee():
    response = client.patch("/api/assets/1/assignment", params={"employee_id": 999999})
    assert response.status_code == 400

def test_asset_list_is_persistent_api_backed():
    response = client.get("/api/assets")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_subscription_rejects_used_seats_over_total():
    response = client.post("/api/subscriptions", json={
        "name": "Invalid", "vendor": "Example", "seats": 2, "used": 3,
        "billing": "Monthly", "cost": 20, "renewal_date": "2027-01-01"
    })
    assert response.status_code == 400

def test_employee_create_and_duplicate_email():
    payload = {"name": "Test User", "email": "test-user-unique@payassured.test", "department": "QA", "role": "Tester"}
    created = client.post("/api/employees", json=payload)
    assert created.status_code == 201
    duplicate = client.post("/api/employees", json=payload)
    assert duplicate.status_code == 409
    client.delete(f"/api/employees/{created.json()['id']}")
