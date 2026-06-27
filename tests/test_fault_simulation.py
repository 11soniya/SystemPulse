import pytest
import requests
import time

BASE_URL = 'http://localhost:5000'

@pytest.mark.integration
def test_cpu_spike_simulation():
    """Test CPU spike fault injection"""
    try:
        response = requests.post(f"{BASE_URL}/api/simulate/cpu-spike", timeout=5)
        assert response.status_code == 200
        data = response.json()
        assert 'message' in data
    except requests.exceptions.RequestException:
        pytest.skip("Application not running")

@pytest.mark.integration
def test_memory_leak_simulation():
    """Test memory leak fault injection"""
    try:
        response = requests.post(f"{BASE_URL}/api/simulate/memory-leak", timeout=5)
        assert response.status_code == 200
        data = response.json()
        assert 'message' in data
    except requests.exceptions.RequestException:
        pytest.skip("Application not running")

@pytest.mark.integration
def test_health_degradation():
    """Test health check during fault injection"""
    try:
        # Normal health check
        response1 = requests.get(f"{BASE_URL}/health", timeout=5)
        status1 = response1.status_code
        
        # Inject fault
        requests.post(f"{BASE_URL}/api/simulate/cpu-spike", timeout=5)
        time.sleep(2)
        
        # Check health again
        response2 = requests.get(f"{BASE_URL}/health", timeout=5)
        status2 = response2.status_code
        
        # Health should degrade or remain stable
        assert status2 in [200, 503]
    except requests.exceptions.RequestException:
        pytest.skip("Application not running")
