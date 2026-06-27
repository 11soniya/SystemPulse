import pytest
import yaml
import os

# Load alert rules
ALERTS_PATH = os.path.join(os.path.dirname(__file__), '../prometheus/alerts.yml')

def test_alerts_file_exists():
    """Test alerts file exists"""
    assert os.path.exists(ALERTS_PATH)

def test_alerts_file_valid_yaml():
    """Test alerts file is valid YAML"""
    with open(ALERTS_PATH) as f:
        data = yaml.safe_load(f)
    assert data is not None
    assert 'groups' in data

def test_critical_alerts_present():
    """Test critical alerts are defined"""
    with open(ALERTS_PATH) as f:
        data = yaml.safe_load(f)
    
    alert_names = []
    for group in data['groups']:
        for rule in group.get('rules', []):
            if 'alert' in rule:
                alert_names.append(rule['alert'])
    
    # Check for critical alerts
    assert 'HighCPUUsage' in alert_names
    assert 'HighMemoryUsage' in alert_names
    assert 'ServiceDown' in alert_names

def test_alert_thresholds():
    """Test alert thresholds are reasonable"""
    with open(ALERTS_PATH) as f:
        data = yaml.safe_load(f)
    
    for group in data['groups']:
        for rule in group.get('rules', []):
            if 'alert' in rule and 'expr' in rule:
                expr = rule['expr']
                # Check CPU threshold
                if 'cpu' in expr.lower() and '>' in expr:
                    assert '90' in expr or '80' in expr
