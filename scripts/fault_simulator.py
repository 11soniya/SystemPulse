#!/usr/bin/env python3
"""
Fault simulator for chaos engineering and resilience testing
"""

import requests
import time
import sys
import threading
import multiprocessing

class FaultSimulator:
    def __init__(self, app_url='http://localhost:5000'):
        self.app_url = app_url
    
    def simulate_cpu_spike(self, duration=30):
        """Simulate CPU spike"""
        print(f"Simulating CPU spike for {duration} seconds...")
        
        try:
            response = requests.post(
                f"{self.app_url}/api/simulate/cpu-spike",
                timeout=5
            )
            
            if response.status_code == 200:
                print("✓ CPU spike simulation started")
                print(f"  Monitoring for {duration} seconds...")
                time.sleep(duration)
                print("✓ CPU spike simulation completed")
                return True
            else:
                print(f"✗ Failed to start CPU spike: Status {response.status_code}")
                return False
        except Exception as e:
            print(f"✗ Error simulating CPU spike: {str(e)}")
            return False
    
    def simulate_memory_leak(self, duration=30):
        """Simulate memory leak"""
        print(f"Simulating memory leak for {duration} seconds...")
        
        try:
            response = requests.post(
                f"{self.app_url}/api/simulate/memory-leak",
                timeout=5
            )
            
            if response.status_code == 200:
                print("✓ Memory leak simulation started")
                print(f"  Allocated 100MB, monitoring for {duration} seconds...")
                time.sleep(duration)
                print("✓ Memory leak simulation completed")
                return True
            else:
                print(f"✗ Failed to start memory leak: Status {response.status_code}")
                return False
        except Exception as e:
            print(f"✗ Error simulating memory leak: {str(e)}")
            return False
    
    def simulate_high_error_rate(self, duration=60, error_rate=0.5):
        """Simulate high error rate by sending invalid requests"""
        print(f"Simulating high error rate ({error_rate*100}%) for {duration} seconds...")
        
        start_time = time.time()
        requests_sent = 0
        errors_generated = 0
        
        while time.time() - start_time < duration:
            try:
                # Send invalid data to generate errors
                if requests_sent % 2 == 0:
                    response = requests.post(
                        f"{self.app_url}/api/data",
                        json=None,  # Invalid data
                        timeout=5
                    )
                    if response.status_code >= 400:
                        errors_generated += 1
                else:
                    # Some valid requests
                    response = requests.post(
                        f"{self.app_url}/api/data",
                        json={'value': 100},
                        timeout=5
                    )
                
                requests_sent += 1
                time.sleep(0.1)  # 10 requests per second
            
            except Exception as e:
                errors_generated += 1
        
        print(f"✓ High error rate simulation completed")
        print(f"  Requests sent: {requests_sent}")
        print(f"  Errors generated: {errors_generated}")
        print(f"  Error rate: {(errors_generated/requests_sent*100):.1f}%")
        
        return True
    
    def simulate_network_latency(self, duration=60, delay=0.5):
        """Simulate network latency"""
        print(f"Simulating network latency ({delay*1000}ms delay) for {duration} seconds...")
        
        start_time = time.time()
        requests_sent = 0
        
        while time.time() - start_time < duration:
            try:
                # Add artificial delay
                time.sleep(delay)
                
                response = requests.get(f"{self.app_url}/health", timeout=5)
                requests_sent += 1
                
                time.sleep(0.1)
            
            except Exception as e:
                pass
        
        print(f"✓ Network latency simulation completed")
        print(f"  Requests sent: {requests_sent}")
        
        return True
    
    def simulate_traffic_spike(self, duration=30, requests_per_second=100):
        """Simulate traffic spike"""
        print(f"Simulating traffic spike ({requests_per_second} req/s) for {duration} seconds...")
        
        def send_request():
            try:
                requests.post(
                    f"{self.app_url}/api/data",
                    json={'value': 100},
                    timeout=5
                )
            except:
                pass
        
        start_time = time.time()
        total_requests = 0
        
        while time.time() - start_time < duration:
            batch_start = time.time()
            
            # Send requests in threads
            threads = []
            for _ in range(requests_per_second):
                thread = threading.Thread(target=send_request)
                thread.start()
                threads.append(thread)
            
            # Wait for batch
            for thread in threads:
                thread.join()
            
            total_requests += requests_per_second
            
            # Sleep to maintain rate
            batch_elapsed = time.time() - batch_start
            if batch_elapsed < 1.0:
                time.sleep(1.0 - batch_elapsed)
        
        print(f"✓ Traffic spike simulation completed")
        print(f"  Total requests sent: {total_requests}")
        print(f"  Average rate: {total_requests/duration:.1f} req/s")
        
        return True
    
    def run_chaos_test(self):
        """Run comprehensive chaos testing scenario"""
        print("=" * 80)
        print("CHAOS TESTING SCENARIO")
        print("=" * 80)
        print()
        
        scenarios = [
            ("CPU Spike", lambda: self.simulate_cpu_spike(20)),
            ("Memory Leak", lambda: self.simulate_memory_leak(20)),
            ("High Error Rate", lambda: self.simulate_high_error_rate(30, 0.5)),
            ("Network Latency", lambda: self.simulate_network_latency(30, 0.3)),
            ("Traffic Spike", lambda: self.simulate_traffic_spike(20, 50))
        ]
        
        for i, (name, test_func) in enumerate(scenarios, 1):
            print(f"\n[{i}/{len(scenarios)}] {name}")
            print("-" * 80)
            success = test_func()
            
            if success:
                print(f"✓ {name} passed")
            else:
                print(f"✗ {name} failed")
            
            # Recovery time between scenarios
            if i < len(scenarios):
                print("\nWaiting 10 seconds for recovery...")
                time.sleep(10)
        
        print("\n" + "=" * 80)
        print("CHAOS TESTING COMPLETED")
        print("=" * 80)

def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Fault simulator for chaos engineering')
    parser.add_argument('--url', default='http://localhost:5000', help='Application URL')
    parser.add_argument('--scenario', choices=['cpu-spike', 'memory-leak', 'high-error-rate', 
                                                'network-latency', 'traffic-spike', 'chaos-test'],
                        help='Fault scenario to simulate')
    parser.add_argument('--duration', type=int, default=30, help='Scenario duration in seconds')
    
    args = parser.parse_args()
    
    simulator = FaultSimulator(args.url)
    
    if args.scenario == 'cpu-spike':
        simulator.simulate_cpu_spike(args.duration)
    elif args.scenario == 'memory-leak':
        simulator.simulate_memory_leak(args.duration)
    elif args.scenario == 'high-error-rate':
        simulator.simulate_high_error_rate(args.duration)
    elif args.scenario == 'network-latency':
        simulator.simulate_network_latency(args.duration)
    elif args.scenario == 'traffic-spike':
        simulator.simulate_traffic_spike(args.duration)
    elif args.scenario == 'chaos-test':
        simulator.run_chaos_test()
    else:
        print("Please specify a --scenario")
        print("Available scenarios: cpu-spike, memory-leak, high-error-rate, network-latency, traffic-spike, chaos-test")
        sys.exit(1)

if __name__ == '__main__':
    main()
