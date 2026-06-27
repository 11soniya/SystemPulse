#!/usr/bin/env python3
"""
Custom metric collector for additional business metrics
"""

import requests
import time
import random
import sys
from concurrent.futures import ThreadPoolExecutor

class MetricCollector:
    def __init__(self, app_url='http://localhost:5000'):
        self.app_url = app_url
        self.data_points_sent = 0
        self.errors = 0
    
    def send_data_point(self, data):
        """Send a single data point to the application"""
        try:
            response = requests.post(
                f"{self.app_url}/api/data",
                json=data,
                timeout=5
            )
            
            if response.status_code in [200, 201]:
                self.data_points_sent += 1
                return True
            else:
                self.errors += 1
                return False
        except Exception as e:
            self.errors += 1
            return False
    
    def generate_sample_data(self):
        """Generate sample data point"""
        return {
            'timestamp': time.time(),
            'value': random.uniform(10, 100),
            'category': random.choice(['A', 'B', 'C']),
            'priority': random.choice(['high', 'medium', 'low'])
        }
    
    def simulate_load(self, duration_seconds=60, rate_per_second=40):
        """Simulate load by sending data points"""
        print(f"Simulating load: {rate_per_second} data points/sec for {duration_seconds} seconds")
        print(f"Total data points to send: {rate_per_second * duration_seconds}")
        print()
        
        start_time = time.time()
        end_time = start_time + duration_seconds
        
        with ThreadPoolExecutor(max_workers=10) as executor:
            while time.time() < end_time:
                batch_start = time.time()
                
                # Send data points in parallel
                futures = []
                for _ in range(rate_per_second):
                    data = self.generate_sample_data()
                    future = executor.submit(self.send_data_point, data)
                    futures.append(future)
                
                # Wait for batch to complete
                for future in futures:
                    future.result()
                
                # Calculate elapsed time and sleep if needed
                batch_elapsed = time.time() - batch_start
                if batch_elapsed < 1.0:
                    time.sleep(1.0 - batch_elapsed)
                
                # Print progress
                elapsed = time.time() - start_time
                rate = self.data_points_sent / elapsed if elapsed > 0 else 0
                print(f"Progress: {elapsed:.1f}s | Sent: {self.data_points_sent} | "
                      f"Rate: {rate:.1f}/s | Errors: {self.errors}")
        
        total_time = time.time() - start_time
        actual_rate = self.data_points_sent / total_time
        
        print()
        print("=" * 60)
        print("Load Simulation Complete")
        print("=" * 60)
        print(f"Duration: {total_time:.2f}s")
        print(f"Data Points Sent: {self.data_points_sent}")
        print(f"Errors: {self.errors}")
        print(f"Success Rate: {(self.data_points_sent / (self.data_points_sent + self.errors) * 100):.2f}%")
        print(f"Actual Rate: {actual_rate:.2f} points/sec")
        print(f"Target Rate: {rate_per_second} points/sec")
        print("=" * 60)
    
    def monitor_metrics(self, interval=5):
        """Monitor and display current metrics"""
        print("Monitoring metrics (Press Ctrl+C to stop)...")
        print()
        
        try:
            while True:
                try:
                    # Get /health endpoint
                    response = requests.get(f"{self.app_url}/health", timeout=5)
                    if response.status_code == 200:
                        data = response.json()
                        
                        print(f"Time: {time.strftime('%H:%M:%S')}")
                        print(f"Status: {data['status']}")
                        print(f"CPU: {data['system']['cpu_percent']:.1f}%")
                        print(f"Memory: {data['system']['memory_percent']:.1f}%")
                        print(f"Disk: {data['system']['disk_percent']:.1f}%")
                        print(f"Active Connections: {data['application']['active_connections']}")
                        print(f"Queue Length: {data['application']['queue_length']}")
                        print(f"Processed: {data['application']['processed_count']}")
                        print(f"Success Rate: {data['application']['success_rate']:.2f}%")
                        print("-" * 40)
                    
                except Exception as e:
                    print(f"Error fetching metrics: {str(e)}")
                
                time.sleep(interval)
        
        except KeyboardInterrupt:
            print("\nMonitoring stopped.")

def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Metric collector and load simulator')
    parser.add_argument('--url', default='http://localhost:5000', help='Application URL')
    parser.add_argument('--simulate-load', action='store_true', help='Simulate load')
    parser.add_argument('--duration', type=int, default=60, help='Load duration in seconds')
    parser.add_argument('--rate', type=int, default=40, help='Data points per second')
    parser.add_argument('--monitor', action='store_true', help='Monitor metrics')
    parser.add_argument('--interval', type=int, default=5, help='Monitor interval in seconds')
    
    args = parser.parse_args()
    
    collector = MetricCollector(args.url)
    
    if args.simulate_load:
        collector.simulate_load(args.duration, args.rate)
    elif args.monitor:
        collector.monitor_metrics(args.interval)
    else:
        print("Please specify --simulate-load or --monitor")
        sys.exit(1)

if __name__ == '__main__':
    main()
