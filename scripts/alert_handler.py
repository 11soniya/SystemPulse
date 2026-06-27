#!/usr/bin/env python3
"""
Custom alert handler for processing and enriching Prometheus alerts
"""

import requests
import json
import time
from datetime import datetime
from typing import Dict, List

class AlertHandler:
    def __init__(self, prometheus_url='http://localhost:9090', alertmanager_url='http://localhost:9093'):
        self.prometheus_url = prometheus_url
        self.alertmanager_url = alertmanager_url
    
    def get_active_alerts(self):
        """Fetch active alerts from Prometheus"""
        try:
            response = requests.get(f"{self.prometheus_url}/api/v1/alerts", timeout=5)
            if response.status_code == 200:
                data = response.json()
                if data['status'] == 'success':
                    return data['data']['alerts']
            return []
        except Exception as e:
            print(f"Error fetching alerts: {str(e)}")
            return []
    
    def get_alertmanager_alerts(self):
        """Fetch alerts from Alertmanager"""
        try:
            response = requests.get(f"{self.alertmanager_url}/api/v2/alerts", timeout=5)
            if response.status_code == 200:
                return response.json()
            return []
        except Exception as e:
            print(f"Error fetching Alertmanager alerts: {str(e)}")
            return []
    
    def enrich_alert(self, alert: Dict) -> Dict:
        """Enrich alert with additional context"""
        enriched = alert.copy()
        
        # Add timestamp
        enriched['processed_at'] = datetime.now().isoformat()
        
        # Add severity emoji
        severity = alert.get('labels', {}).get('severity', 'info')
        severity_emoji = {
            'critical': '🚨',
            'warning': '⚠️',
            'info': 'ℹ️'
        }
        enriched['severity_emoji'] = severity_emoji.get(severity, '❓')
        
        # Add suggested actions
        alertname = alert.get('labels', {}).get('alertname', '')
        actions = self.get_suggested_actions(alertname)
        if actions:
            enriched['suggested_actions'] = actions
        
        return enriched
    
    def get_suggested_actions(self, alertname: str) -> List[str]:
        """Get suggested actions for an alert"""
        actions_map = {
            'HighCPUUsage': [
                'Check for runaway processes',
                'Review recent deployments',
                'Consider scaling horizontally'
            ],
            'HighMemoryUsage': [
                'Check for memory leaks',
                'Review application logs',
                'Consider increasing memory limits'
            ],
            'HighErrorRate': [
                'Check application logs',
                'Review recent changes',
                'Verify external dependencies'
            ],
            'SlowResponseTime': [
                'Check database query performance',
                'Review network latency',
                'Check for resource constraints'
            ],
            'ServiceDown': [
                'Check service logs',
                'Verify network connectivity',
                'Attempt service restart'
            ]
        }
        
        return actions_map.get(alertname, [])
    
    def group_alerts_by_severity(self, alerts: List[Dict]) -> Dict[str, List[Dict]]:
        """Group alerts by severity"""
        grouped = {
            'critical': [],
            'warning': [],
            'info': []
        }
        
        for alert in alerts:
            severity = alert.get('labels', {}).get('severity', 'info')
            if severity in grouped:
                grouped[severity].append(alert)
        
        return grouped
    
    def display_alerts(self, alerts: List[Dict]):
        """Display alerts in a formatted way"""
        if not alerts:
            print("✓ No active alerts")
            return
        
        enriched_alerts = [self.enrich_alert(alert) for alert in alerts]
        grouped = self.group_alerts_by_severity(enriched_alerts)
        
        print("=" * 80)
        print(f"ALERT DASHBOARD - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 80)
        
        for severity in ['critical', 'warning', 'info']:
            severity_alerts = grouped[severity]
            if severity_alerts:
                print(f"\n{severity.upper()} ({len(severity_alerts)} alerts)")
                print("-" * 80)
                
                for alert in severity_alerts:
                    emoji = alert.get('severity_emoji', '')
                    alertname = alert.get('labels', {}).get('alertname', 'Unknown')
                    summary = alert.get('annotations', {}).get('summary', 'No summary')
                    description = alert.get('annotations', {}).get('description', 'No description')
                    
                    print(f"\n{emoji} {alertname}")
                    print(f"   Summary: {summary}")
                    print(f"   Description: {description}")
                    
                    if 'suggested_actions' in alert:
                        print(f"   Suggested Actions:")
                        for action in alert['suggested_actions']:
                            print(f"      • {action}")
        
        print("\n" + "=" * 80)
        print(f"Total: {len(alerts)} active alerts")
        print("=" * 80)
    
    def monitor_alerts(self, interval=30):
        """Continuously monitor and display alerts"""
        print(f"Monitoring alerts every {interval} seconds. Press Ctrl+C to stop.\n")
        
        try:
            while True:
                alerts = self.get_active_alerts()
                self.display_alerts(alerts)
                print(f"\nRefreshing in {interval} seconds...")
                time.sleep(interval)
        except KeyboardInterrupt:
            print("\n\nAlert monitoring stopped.")
    
    def send_custom_alert(self, alertname: str, severity: str, summary: str, description: str):
        """Send a custom alert to Alertmanager"""
        alert = {
            "labels": {
                "alertname": alertname,
                "severity": severity,
                "component": "custom"
            },
            "annotations": {
                "summary": summary,
                "description": description
            },
            "startsAt": datetime.now().isoformat()
        }
        
        try:
            response = requests.post(
                f"{self.alertmanager_url}/api/v2/alerts",
                json=[alert],
                timeout=5
            )
            
            if response.status_code == 200:
                print(f"✓ Custom alert sent: {alertname}")
                return True
            else:
                print(f"✗ Failed to send alert: Status {response.status_code}")
                return False
        except Exception as e:
            print(f"✗ Error sending alert: {str(e)}")
            return False

def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Alert handler and monitor')
    parser.add_argument('--prometheus', default='http://localhost:9090', help='Prometheus URL')
    parser.add_argument('--alertmanager', default='http://localhost:9093', help='Alertmanager URL')
    parser.add_argument('--monitor', action='store_true', help='Monitor alerts')
    parser.add_argument('--interval', type=int, default=30, help='Monitor interval in seconds')
    parser.add_argument('--send-alert', action='store_true', help='Send custom alert')
    parser.add_argument('--alertname', help='Alert name')
    parser.add_argument('--severity', default='info', choices=['critical', 'warning', 'info'], help='Alert severity')
    parser.add_argument('--summary', help='Alert summary')
    parser.add_argument('--description', help='Alert description')
    
    args = parser.parse_args()
    
    handler = AlertHandler(args.prometheus, args.alertmanager)
    
    if args.monitor:
        handler.monitor_alerts(args.interval)
    elif args.send_alert:
        if not all([args.alertname, args.summary, args.description]):
            print("Error: --alertname, --summary, and --description are required for sending alerts")
            return 1
        
        handler.send_custom_alert(args.alertname, args.severity, args.summary, args.description)
    else:
        # Just display current alerts
        alerts = handler.get_active_alerts()
        handler.display_alerts(alerts)

if __name__ == '__main__':
    main()
