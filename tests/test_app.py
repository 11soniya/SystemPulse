import pytest
from app.main import app

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_index(client):
    """Test index endpoint"""
    response = client.get('/')
    assert response.status_code == 200
    data = response.get_json()
    assert data['service'] == 'monitoring-app'
    assert data['status'] == 'running'

def test_health(client):
    """Test health endpoint"""
    response = client.get('/health')
    assert response.status_code in [200, 503]
    data = response.get_json()
    assert 'status' in data
    assert 'system' in data
    assert 'application' in data

def test_metrics_endpoint(client):
    """Test metrics endpoint"""
    response = client.get('/metrics')
    assert response.status_code == 200
    assert b'app_requests_total' in response.data

def test_process_data_valid(client):
    """Test data processing with valid data"""
    response = client.post('/api/data', json={'value': 100, 'category': 'A'})
    assert response.status_code in [200, 500]  # May fail in simulation
    data = response.get_json()
    assert 'status' in data

def test_process_data_invalid(client):
    """Test data processing with invalid data"""
    response = client.post('/api/data', json=None)
    assert response.status_code == 400
    data = response.get_json()
    assert 'error' in data

def test_get_load(client):
    """Test load endpoint"""
    response = client.get('/api/load')
    assert response.status_code == 200
    data = response.get_json()
    assert 'cpu_percent' in data
    assert 'memory_percent' in data
    assert 'disk_percent' in data

def test_404(client):
    """Test 404 error handling"""
    response = client.get('/nonexistent')
    assert response.status_code == 404
    data = response.get_json()
    assert 'error' in data
