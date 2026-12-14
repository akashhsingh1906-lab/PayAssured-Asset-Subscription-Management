from fastapi.testclient import TestClient
from app.main import app
client=TestClient(app)
def test_health(): assert client.get('/health').json()['status']=='ok'
def test_dashboard_shape():
 r=client.get('/api/dashboard'); assert r.status_code==200
 assert {'total_assets','assigned_assets','employees','subscriptions','monthly_spend'} <= set(r.json())
def test_assignment_rejects_unknown_employee():
 r=client.patch('/api/assets/1/assignment',params={'employee_id':99999}); assert r.status_code==400
