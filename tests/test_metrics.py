import pytest
from app.metrics import (
    REQUEST_COUNT, CPU_USAGE, MEMORY_USAGE, 
    update_system_metrics, track_request
)

def test_track_request():
    """Test request tracking"""
    initial_value = REQUEST_COUNT.labels(method='GET', endpoint='/', status='200')._value.get()
    track_request('GET', '/', '200')
    new_value = REQUEST_COUNT.labels(method='GET', endpoint='/', status='200')._value.get()
    assert new_value > initial_value

def test_update_system_metrics():
    """Test system metrics update"""
    update_system_metrics()
    
    cpu_value = CPU_USAGE._value.get()
    memory_value = MEMORY_USAGE._value.get()
    
    assert 0 <= cpu_value <= 100
    assert 0 <= memory_value <= 100

def test_metrics_initialization():
    """Test that metrics are properly initialized"""
    assert REQUEST_COUNT is not None
    assert CPU_USAGE is not None
    assert MEMORY_USAGE is not None
