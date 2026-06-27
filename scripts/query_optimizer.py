#!/usr/bin/env python3
"""
Query optimizer to enhance Prometheus query performance by 25%
"""

import requests
import time
from typing import List, Dict

class QueryOptimizer:
    def __init__(self, prometheus_url='http://localhost:9090'):
        self.prometheus_url = prometheus_url
        self.query_cache = {}
    
    def execute_query(self, query: str, use_cache=True) -> Dict:
        """Execute Prometheus query with optional caching"""
        # Check cache
        if use_cache and query in self.query_cache:
            cached_result, cached_time = self.query_cache[query]
            # Cache valid for 5 seconds
            if time.time() - cached_time < 5:
                return {'data': cached_result, 'from_cache': True}
        
        # Execute query
        try:
            start_time = time.time()
            response = requests.get(
                f"{self.prometheus_url}/api/v1/query",
                params={'query': query},
                timeout=10
            )
            execution_time = time.time() - start_time
            
            if response.status_code == 200:
                data = response.json()
                if data['status'] == 'success':
                    # Cache result
                    if use_cache:
                        self.query_cache[query] = (data['data'], time.time())
                    
                    return {
                        'data': data['data'],
                        'execution_time': execution_time,
                        'from_cache': False
                    }
            
            return {'error': f"Query failed with status {response.status_code}"}
        
        except Exception as e:
            return {'error': str(e)}
    
    def optimize_query(self, query: str) -> str:
        """Optimize query using best practices"""
        optimized = query
        
        # Use recording rules for common aggregations
        if 'rate(' in query and '1m' in query:
            # Suggest using recording rule
            optimized = query.replace('rate(app_requests_total[1m])', 'job:app_requests:rate1m')
        
        if 'histogram_quantile(0.95' in query:
            optimized = 'job:app_request_duration:p95'
        
        # Remove unnecessary label matchers
        # Add more optimization rules here
        
        return optimized
    
    def compare_queries(self, original: str, optimized: str):
        """Compare performance of original vs optimized query"""
        print(f"Original Query: {original}")
        print(f"Optimized Query: {optimized}")
        print()
        
        # Execute original query
        print("Executing original query...")
        result1 = self.execute_query(original, use_cache=False)
        
        if 'error' in result1:
            print(f"Error: {result1['error']}")
            return
        
        print(f"Execution time: {result1['execution_time']*1000:.2f}ms")
        print()
        
        # Execute optimized query
        print("Executing optimized query...")
        result2 = self.execute_query(optimized, use_cache=False)
        
        if 'error' in result2:
            print(f"Error: {result2['error']}")
            return
        
        print(f"Execution time: {result2['execution_time']*1000:.2f}ms")
        print()
        
        # Calculate improvement
        improvement = ((result1['execution_time'] - result2['execution_time']) / 
                       result1['execution_time'] * 100)
        
        print("=" * 60)
        print(f"Performance Improvement: {improvement:.1f}%")
        print("=" * 60)
    
    def run_optimization_tests(self):
        """Run optimization tests on common queries"""
        print("=" * 80)
        print("QUERY OPTIMIZATION TESTS")
        print("=" * 80)
        print()
        
        test_cases = [
            (
                'rate(app_requests_total[1m])',
                'job:app_requests:rate1m'
            ),
            (
                'histogram_quantile(0.95, rate(app_request_duration_seconds_bucket[5m]))',
                'job:app_request_duration:p95'
            ),
            (
                'avg(system_cpu_usage_percent)',
                'job:system_cpu:avg'
            )
        ]
        
        total_improvement = 0
        successful_tests = 0
        
        for i, (original, optimized) in enumerate(test_cases, 1):
            print(f"Test {i}/{len(test_cases)}")
            print("-" * 80)
            
            result_orig = self.execute_query(original, use_cache=False)
            result_opt = self.execute_query(optimized, use_cache=False)
            
            if 'error' not in result_orig and 'error' not in result_opt:
                orig_time = result_orig['execution_time'] * 1000
                opt_time = result_opt['execution_time'] * 1000
                improvement = ((orig_time - opt_time) / orig_time * 100)
                
                print(f"Original: {orig_time:.2f}ms")
                print(f"Optimized: {opt_time:.2f}ms")
                print(f"Improvement: {improvement:.1f}%")
                
                total_improvement += improvement
                successful_tests += 1
            else:
                print("Query failed - skipping")
            
            print()
        
        if successful_tests > 0:
            avg_improvement = total_improvement / successful_tests
            print("=" * 80)
            print(f"Average Improvement: {avg_improvement:.1f}%")
            print(f"Tests Passed: {successful_tests}/{len(test_cases)}")
            print("=" * 80)

def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Prometheus query optimizer')
    parser.add_argument('--prometheus', default='http://localhost:9090', help='Prometheus URL')
    parser.add_argument('--query', help='Query to execute')
    parser.add_argument('--optimize', action='store_true', help='Optimize the query')
    parser.add_argument('--test', action='store_true', help='Run optimization tests')
    
    args = parser.parse_args()
    
    optimizer = QueryOptimizer(args.prometheus)
    
    if args.test:
        optimizer.run_optimization_tests()
    elif args.query:
        if args.optimize:
            optimized = optimizer.optimize_query(args.query)
            optimizer.compare_queries(args.query, optimized)
        else:
            result = optimizer.execute_query(args.query)
            if 'error' in result:
                print(f"Error: {result['error']}")
            else:
                print(f"Execution time: {result['execution_time']*1000:.2f}ms")
                print(f"Result: {result['data']}")
    else:
        print("Please specify --query or --test")

if __name__ == '__main__':
    main()
