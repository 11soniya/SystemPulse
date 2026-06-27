#!/usr/bin/env python3
"""
Custom health checker that monitors services beyond simple HTTP checks
"""

import requests
import time
import sys
import psutil
from datetime import datetime

class HealthChecker:
    def __init__(self, app_url='http://localhost:5000'):
        self.app_url = app_url
        self.checks_passed = 0
        self.checks_failed = 0
    
    def check_http_health(self):
        """Check HTTP /health endpoint"""
        try:
            response = requests.get(f"{self.app_url}/health", timeout=5)
            if response.status_code == 200:
                data = response.json()
                print(f"✓ HTTP Health Check: {data['status']}")
                return True, data
            else:
                print(f"✗ HTTP Health Check Failed: Status {response.status_code}")
                return False, None
        except Exception as e:
            print(f"✗ HTTP Health Check Failed: {str(e)}")
            return False, None
    
    def check_metrics_endpoint(self):
        """Check if metrics endpoint is responding"""
        try:
            response = requests.get(f"{self.app_url}/metrics", timeout=5)
            if response.status_code == 200:
                print(f"✓ Metrics Endpoint: Available ({len(response.text)} bytes)")
                return True
            else:
                print(f"✗ Metrics Endpoint Failed: Status {response.status_code}")
                return False
        except Exception as e:
            print(f"✗ Metrics Endpoint Failed: {str(e)}")
            return False
    
    def check_system_resources(self):
        """Check system resource thresholds"""
        cpu_percent = psutil.cpu_percent(interval=1)
        memory_percent = psutil.virtual_memory().percent
        disk_percent = psutil.disk_usage('/').percent
        
        checks_passed = True
        
        if cpu_percent > 90:
            print(f"✗ CPU Usage Critical: {cpu_percent}%")
            checks_passed = False
        elif cpu_percent > 80:
            print(f"⚠ CPU Usage Warning: {cpu_percent}%")
        else:
            print(f"✓ CPU Usage OK: {cpu_percent}%")
        
        if memory_percent > 95:
            print(f"✗ Memory Usage Critical: {memory_percent}%")
            checks_passed = False
        elif memory_percent > 85:
            print(f"⚠ Memory Usage Warning: {memory_percent}%")
        else:
            print(f"✓ Memory Usage OK: {memory_percent}%")
        
        if disk_percent > 90:
            print(f"✗ Disk Usage Critical: {disk_percent}%")
            checks_passed = False
        elif disk_percent > 80:
            print(f"⚠ Disk Usage Warning: {disk_percent}%")
        else:
            print(f"✓ Disk Usage OK: {disk_percent}%")
        
        return checks_passed
    
    def check_response_time(self):
        """Check API response time"""
        try:
            start_time = time.time()
            response = requests.get(f"{self.app_url}/", timeout=5)
            response_time = (time.time() - start_time) * 1000  # Convert to ms
            
            if response_time > 1000:
                print(f"✗ Response Time Critical: {response_time:.2f}ms")
                return False
            elif response_time > 500:
                print(f"⚠ Response Time Warning: {response_time:.2f}ms")
                return True
            else:
                print(f"✓ Response Time OK: {response_time:.2f}ms")
                return True
        except Exception as e:
            print(f"✗ Response Time Check Failed: {str(e)}")
            return False
    
    def run_all_checks(self):
        """Run all health checks"""
        print("=" * 60)
        print(f"Health Check Report - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 60)
        
        # HTTP health check
        http_ok, health_data = self.check_http_health()
        if http_ok:
            self.checks_passed += 1
        else:
            self.checks_failed += 1
        
        print()
        
        # Metrics endpoint check
        if self.check_metrics_endpoint():
            self.checks_passed += 1
        else:
            self.checks_failed += 1
        
        print()
        
        # System resources check
        if self.check_system_resources():
            self.checks_passed += 1
        else:
            self.checks_failed += 1
        
        print()
        
        # Response time check
        if self.check_response_time():
            self.checks_passed += 1
        else:
            self.checks_failed += 1
        
        print()
        print("=" * 60)
        print(f"Summary: {self.checks_passed} passed, {self.checks_failed} failed")
        print("=" * 60)
        
        return self.checks_failed == 0

def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Health checker for monitoring app')
    parser.add_argument('--url', default='http://localhost:5000', help='Application URL')
    parser.add_argument('--interval', type=int, help='Run continuously with interval (seconds)')
    
    args = parser.parse_args()
    
    if args.interval:
        print(f"Running health checks every {args.interval} seconds. Press Ctrl+C to stop.")
        try:
            while True:
                checker = HealthChecker(args.url)
                checker.run_all_checks()
                print(f"\nWaiting {args.interval} seconds...\n")
                time.sleep(args.interval)
        except KeyboardInterrupt:
            print("\nHealth checker stopped.")
            sys.exit(0)
    else:
        checker = HealthChecker(args.url)
        success = checker.run_all_checks()
        sys.exit(0 if success else 1)

if __name__ == '__main__':
    main()
