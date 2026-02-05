"""
Analyze benchmark results
"""

import json
import pandas as pd
import numpy as np
from scipy import stats
from typing import Dict, List
from pathlib import Path


class BenchmarkAnalyzer:
    """Analyze and compare benchmark results"""
    
    def __init__(self, results_file: str):
        """Load results from JSON file"""
        with open(results_file, 'r') as f:
            data = json.load(f)
        
        self.metadata = data['metadata']
        self.df = pd.DataFrame(data['results'])
    
    def calculate_metrics(self) -> Dict:
        """Calculate comprehensive metrics"""
        successful = self.df[self.df['success']]
        
        if len(successful) == 0:
            return {'error': 'No successful requests'}
        
        latencies = successful['latency'].values * 1000  # Convert to ms
        
        metrics = {
            # Success metrics
            'total_requests': len(self.df),
            'successful_requests': len(successful),
            'failed_requests': len(self.df) - len(successful),
            'success_rate': len(successful) / len(self.df) * 100,
            
            # Latency percentiles (ms)
            'p50_latency': np.percentile(latencies, 50),
            'p90_latency': np.percentile(latencies, 90),
            'p95_latency': np.percentile(latencies, 95),
            'p99_latency': np.percentile(latencies, 99),
            'p999_latency': np.percentile(latencies, 99.9),
            
            # Summary statistics
            'mean_latency': np.mean(latencies),
            'median_latency': np.median(latencies),
            'std_latency': np.std(latencies),
            'min_latency': np.min(latencies),
            'max_latency': np.max(latencies),
            
            # Throughput
            'duration': self.df['timestamp'].max() - self.df['timestamp'].min(),
            'throughput': len(successful) / (self.df['timestamp'].max() - self.df['timestamp'].min()),
            
            # Error analysis
            'timeout_count': len(self.df[self.df.get('error', '') == 'timeout']),
            'error_types': self.df[~self.df['success']].get('error', pd.Series()).value_counts().to_dict()
        }
        
        return metrics
    
    def print_summary(self):
        """Print formatted summary"""
        metrics = self.calculate_metrics()
        
        print("="*60)
        print("BENCHMARK RESULTS SUMMARY")
        print("="*60)
        
        print(f"\nRequest Statistics:")
        print(f"  Total requests:      {metrics['total_requests']}")
        print(f"  Successful:          {metrics['successful_requests']}")
        print(f"  Failed:              {metrics['failed_requests']}")
        print(f"  Success rate:        {metrics['success_rate']:.2f}%")
        
        print(f"\nLatency (ms):")
        print(f"  P50:   {metrics['p50_latency']:.2f}")
        print(f"  P90:   {metrics['p90_latency']:.2f}")
        print(f"  P95:   {metrics['p95_latency']:.2f}")
        print(f"  P99:   {metrics['p99_latency']:.2f}")
        print(f"  P99.9: {metrics['p999_latency']:.2f}")
        
        print(f"\nSummary Statistics:")
        print(f"  Mean:   {metrics['mean_latency']:.2f} ms")
        print(f"  Median: {metrics['median_latency']:.2f} ms")
        print(f"  Std:    {metrics['std_latency']:.2f} ms")
        print(f"  Min:    {metrics['min_latency']:.2f} ms")
        print(f"  Max:    {metrics['max_latency']:.2f} ms")
        
        print(f"\nThroughput:")
        print(f"  Duration:   {metrics['duration']:.2f} s")
        print(f"  Throughput: {metrics['throughput']:.2f} req/s")
        
        if metrics['timeout_count'] > 0:
            print(f"\nErrors:")
            print(f"  Timeouts: {metrics['timeout_count']}")


def compare_configurations(baseline_file: str, istio_file: str) -> Dict:
    """
    Compare baseline vs Istio configurations.
    
    Args:
        baseline_file: Path to baseline results
        istio_file: Path to Istio results
        
    Returns:
        Dictionary with comparison metrics
    """
    print("="*60)
    print("CONFIGURATION COMPARISON")
    print("="*60)
    
    baseline = BenchmarkAnalyzer(baseline_file)
    istio = BenchmarkAnalyzer(istio_file)
    
    baseline_metrics = baseline.calculate_metrics()
    istio_metrics = istio.calculate_metrics()
    
    # Calculate overhead
    comparison = {}
    
    for metric in ['p50_latency', 'p95_latency', 'p99_latency', 'mean_latency']:
        baseline_val = baseline_metrics[metric]
        istio_val = istio_metrics[metric]
        overhead = ((istio_val - baseline_val) / baseline_val) * 100
        
        comparison[metric] = {
            'baseline': baseline_val,
            'istio': istio_val,
            'overhead_pct': overhead
        }
    
    # Throughput comparison
    comparison['throughput'] = {
        'baseline': baseline_metrics['throughput'],
        'istio': istio_metrics['throughput'],
        'reduction_pct': ((baseline_metrics['throughput'] - istio_metrics['throughput']) / 
                         baseline_metrics['throughput']) * 100
    }
    
    # Success rate
    comparison['success_rate'] = {
        'baseline': baseline_metrics['success_rate'],
        'istio': istio_metrics['success_rate'],
        'improvement_pct': istio_metrics['success_rate'] - baseline_metrics['success_rate']
    }
    
    # Statistical significance test
    baseline_latencies = baseline.df[baseline.df['success']]['latency'].values
    istio_latencies = istio.df[istio.df['success']]['latency'].values
    
    t_stat, p_value = stats.ttest_ind(baseline_latencies, istio_latencies)
    
    comparison['statistical_test'] = {
        't_statistic': t_stat,
        'p_value': p_value,
        'significant': p_value < 0.05
    }
    
    # Print comparison
    print("\nLatency Comparison:")
    for metric in ['p50_latency', 'p95_latency', 'p99_latency']:
        c = comparison[metric]
        print(f"  {metric.upper()}:")
        print(f"    Baseline: {c['baseline']:.2f} ms")
        print(f"    Istio:    {c['istio']:.2f} ms")
        print(f"    Overhead: {c['overhead_pct']:+.1f}%")
    
    print(f"\nThroughput:")
    c = comparison['throughput']
    print(f"  Baseline: {c['baseline']:.2f} req/s")
    print(f"  Istio:    {c['istio']:.2f} req/s")
    print(f"  Reduction: {c['reduction_pct']:.1f}%")
    
    print(f"\nSuccess Rate:")
    c = comparison['success_rate']
    print(f"  Baseline: {c['baseline']:.2f}%")
    print(f"  Istio:    {c['istio']:.2f}%")
    print(f"  Change:   {c['improvement_pct']:+.2f} percentage points")
    
    print(f"\nStatistical Significance:")
    print(f"  t-statistic: {comparison['statistical_test']['t_statistic']:.4f}")
    print(f"  p-value:     {comparison['statistical_test']['p_value']:.4f}")
    print(f"  Significant: {'Yes' if comparison['statistical_test']['significant'] else 'No'}")
    
    return comparison


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Analyze benchmark results')
    parser.add_argument('--baseline', type=str,
                       help='Baseline results file')
    parser.add_argument('--istio', type=str,
                       help='Istio results file')
    parser.add_argument('--single', type=str,
                       help='Single results file to analyze')
    parser.add_argument('--output', type=str,
                       help='Output file for comparison JSON')
    
    args = parser.parse_args()
    
    if args.single:
        analyzer = BenchmarkAnalyzer(args.single)
        analyzer.print_summary()
    
    elif args.baseline and args.istio:
        comparison = compare_configurations(args.baseline, args.istio)
        
        if args.output:
            with open(args.output, 'w') as f:
                json.dump(comparison, f, indent=2)
            print(f"\nComparison saved to {args.output}")
