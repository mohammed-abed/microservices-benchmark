"""
Load generator for microservices benchmark
"""

import requests
import time
import numpy as np
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Dict
import json
from datetime import datetime
from tqdm import tqdm


class LoadGenerator:
    """Generate various load patterns for benchmarking"""
    
    def __init__(self, base_url: str):
        """
        Initialize load generator.
        
        Args:
            base_url: Base URL of service A (e.g., http://service-a:5000)
        """
        self.base_url = base_url
        self.endpoint = f"{base_url}/api/process"
    
    def send_request(self, request_id: int) -> Dict:
        """
        Send single request and measure latency.
        
        Args:
            request_id: Unique request identifier
            
        Returns:
            Dictionary with request results
        """
        start_time = time.time()
        
        try:
            response = requests.post(
                self.endpoint,
                json={'iterations': np.random.randint(500, 1500), 'id': request_id},
                timeout=10
            )
            
            latency = time.time() - start_time
            
            return {
                'request_id': request_id,
                'status_code': response.status_code,
                'latency': latency,
                'success': response.status_code == 200,
                'timestamp': time.time(),
                'response': response.json() if response.status_code == 200 else None
            }
        
        except requests.exceptions.Timeout:
            return {
                'request_id': request_id,
                'status_code': 504,
                'latency': time.time() - start_time,
                'success': False,
                'error': 'timeout',
                'timestamp': time.time()
            }
        
        except Exception as e:
            return {
                'request_id': request_id,
                'status_code': 0,
                'latency': time.time() - start_time,
                'success': False,
                'error': str(e),
                'timestamp': time.time()
            }
    
    def constant_load(self, rps: int, duration: int) -> List[Dict]:
        """
        Generate constant requests per second.
        
        Args:
            rps: Requests per second
            duration: Duration in seconds
            
        Returns:
            List of result dictionaries
        """
        print(f"Generating constant load: {rps} req/s for {duration}s")
        
        results = []
        start_time = time.time()
        request_id = 0
        
        with ThreadPoolExecutor(max_workers=min(rps * 2, 100)) as executor:
            with tqdm(total=rps * duration, desc="Requests") as pbar:
                while time.time() - start_time < duration:
                    batch_start = time.time()
                    
                    # Submit batch of requests
                    futures = [
                        executor.submit(self.send_request, request_id + i)
                        for i in range(rps)
                    ]
                    
                    request_id += rps
                    
                    # Collect results
                    for future in as_completed(futures):
                        results.append(future.result())
                        pbar.update(1)
                    
                    # Sleep to maintain target RPS
                    elapsed = time.time() - batch_start
                    if elapsed < 1.0:
                        time.sleep(1.0 - elapsed)
        
        return results
    
    def burst_load(self, burst_size: int, burst_interval: int, num_bursts: int) -> List[Dict]:
        """
        Generate bursty traffic pattern.
        
        Args:
            burst_size: Number of requests per burst
            burst_interval: Seconds between bursts
            num_bursts: Total number of bursts
            
        Returns:
            List of result dictionaries
        """
        print(f"Generating {num_bursts} bursts of {burst_size} requests")
        
        results = []
        
        with ThreadPoolExecutor(max_workers=200) as executor:
            for burst in tqdm(range(num_bursts), desc="Bursts"):
                burst_start = time.time()
                
                # Submit burst
                futures = [
                    executor.submit(self.send_request, burst * burst_size + i)
                    for i in range(burst_size)
                ]
                
                # Collect results
                for future in as_completed(futures):
                    results.append(future.result())
                
                # Wait for interval
                if burst < num_bursts - 1:
                    elapsed = time.time() - burst_start
                    if elapsed < burst_interval:
                        time.sleep(burst_interval - elapsed)
        
        return results
    
    def ramp_load(self, start_rps: int, end_rps: int, duration: int) -> List[Dict]:
        """
        Gradually increase load from start_rps to end_rps.
        
        Args:
            start_rps: Initial requests per second
            end_rps: Final requests per second
            duration: Duration in seconds
            
        Returns:
            List of result dictionaries
        """
        print(f"Ramping load from {start_rps} to {end_rps} RPS over {duration}s")
        
        results = []
        start_time = time.time()
        request_id = 0
        
        with ThreadPoolExecutor(max_workers=200) as executor:
            with tqdm(total=duration, desc="Seconds") as pbar:
                while time.time() - start_time < duration:
                    batch_start = time.time()
                    elapsed = time.time() - start_time
                    
                    # Calculate current RPS (linear ramp)
                    progress = elapsed / duration
                    current_rps = int(start_rps + (end_rps - start_rps) * progress)
                    
                    # Submit requests
                    futures = [
                        executor.submit(self.send_request, request_id + i)
                        for i in range(current_rps)
                    ]
                    
                    request_id += current_rps
                    
                    # Collect results
                    for future in as_completed(futures):
                        results.append(future.result())
                    
                    # Maintain timing
                    elapsed_batch = time.time() - batch_start
                    if elapsed_batch < 1.0:
                        time.sleep(1.0 - elapsed_batch)
                    
                    pbar.update(1)
        
        return results
    
    def save_results(self, results: List[Dict], filename: str):
        """Save results to JSON file"""
        output = {
            'metadata': {
                'base_url': self.base_url,
                'timestamp': datetime.now().isoformat(),
                'total_requests': len(results)
            },
            'results': results
        }
        
        with open(filename, 'w') as f:
            json.dump(output, f, indent=2)
        
        print(f"Results saved to {filename}")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Microservices load generator')
    parser.add_argument('--url', type=str, required=True,
                       help='Base URL of service A')
    parser.add_argument('--workload', type=str, required=True,
                       choices=['constant', 'burst', 'ramp'],
                       help='Workload pattern')
    parser.add_argument('--rps', type=int, default=50,
                       help='Requests per second (constant load)')
    parser.add_argument('--duration', type=int, default=300,
                       help='Duration in seconds')
    parser.add_argument('--burst-size', type=int, default=100,
                       help='Burst size')
    parser.add_argument('--burst-interval', type=int, default=10,
                       help='Seconds between bursts')
    parser.add_argument('--num-bursts', type=int, default=20,
                       help='Number of bursts')
    parser.add_argument('--start-rps', type=int, default=10,
                       help='Starting RPS (ramp)')
    parser.add_argument('--end-rps', type=int, default=200,
                       help='Ending RPS (ramp)')
    parser.add_argument('--output', type=str, default='results/load_test.json',
                       help='Output file')
    
    args = parser.parse_args()
    
    generator = LoadGenerator(args.url)
    
    if args.workload == 'constant':
        results = generator.constant_load(args.rps, args.duration)
    elif args.workload == 'burst':
        results = generator.burst_load(args.burst_size, args.burst_interval, args.num_bursts)
    elif args.workload == 'ramp':
        results = generator.ramp_load(args.start_rps, args.end_rps, args.duration)
    
    generator.save_results(results, args.output)
    
    # Quick summary
    import pandas as pd
    df = pd.DataFrame(results)
    success_rate = df['success'].mean() * 100
    
    successful = df[df['success']]
    if len(successful) > 0:
        p50 = successful['latency'].quantile(0.5) * 1000
        p95 = successful['latency'].quantile(0.95) * 1000
        p99 = successful['latency'].quantile(0.99) * 1000
        
        print(f"\nQuick Summary:")
        print(f"  Total requests: {len(results)}")
        print(f"  Success rate: {success_rate:.1f}%")
        print(f"  Latency - P50: {p50:.1f}ms, P95: {p95:.1f}ms, P99: {p99:.1f}ms")
```
