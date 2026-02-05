"""
Visualization for benchmark results
"""

import json
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from pathlib import Path

sns.set_style("whitegrid")


def plot_latency_distribution(baseline_file: str, istio_file: str, output_file: str):
    """Plot latency distribution comparison"""
    
    with open(baseline_file) as f:
        baseline_data = json.load(f)
    with open(istio_file) as f:
        istio_data = json.load(f)
    
    baseline_df = pd.DataFrame(baseline_data['results'])
    istio_df = pd.DataFrame(istio_data['results'])
    
    baseline_latencies = baseline_df[baseline_df['success']]['latency'].values * 1000
    istio_latencies = istio_df[istio_df['success']]['latency'].values * 1000
    
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    # Histogram
    ax = axes[0, 0]
    ax.hist(baseline_latencies, bins=50, alpha=0.6, label='Baseline', color='blue')
    ax.hist(istio_latencies, bins=50, alpha=0.6, label='Istio', color='red')
    ax.set_xlabel('Latency (ms)', fontsize=11)
    ax.set_ylabel('Frequency', fontsize=11)
    ax.set_title('Latency Distribution', fontsize=12, fontweight='bold')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    # Box plot
    ax = axes[0, 1]
    data_to_plot = [baseline_latencies, istio_latencies]
    bp = ax.boxplot(data_to_plot, labels=['Baseline', 'Istio'], patch_artist=True)
    bp['boxes'][0].set_facecolor('lightblue')
    bp['boxes'][1].set_facecolor('lightcoral')
    ax.set_ylabel('Latency (ms)', fontsize=11)
    ax.set_title('Latency Box Plot', fontsize=12, fontweight='bold')
    ax.grid(True, alpha=0.3, axis='y')
    
    # Percentile comparison
    ax = axes[1, 0]
    percentiles = [50, 90, 95, 99, 99.9]
    baseline_pcts = [np.percentile(baseline_latencies, p) for p in percentiles]
    istio_pcts = [np.percentile(istio_latencies, p) for p in percentiles]
    
    x = np.arange(len(percentiles))
    width = 0.35
    ax.bar(x - width/2, baseline_pcts, width, label='Baseline', color='blue', alpha=0.7)
    ax.bar(x + width/2, istio_pcts, width, label='Istio', color='red', alpha=0.7)
    
    ax.set_ylabel('Latency (ms)', fontsize=11)
    ax.set_title('Latency Percentiles', fontsize=12, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels([f'P{p}' for p in percentiles])
    ax.legend()
    ax.grid(True, alpha=0.3, axis='y')
    
    # CDF
    ax = axes[1, 1]
    baseline_sorted = np.sort(baseline_latencies)
    istio_sorted = np.sort(istio_latencies)
    baseline_cdf = np.arange(1, len(baseline_sorted) + 1) / len(baseline_sorted)
    istio_cdf = np.arange(1, len(istio_sorted) + 1) / len(istio_sorted)
    
    ax.plot(baseline_sorted, baseline_cdf, label='Baseline', linewidth=2, color='blue')
    ax.plot(istio_sorted, istio_cdf, label='Istio', linewidth=2, color='red')
    ax.set_xlabel('Latency (ms)', fontsize=11)
    ax.set_ylabel('CDF', fontsize=11)
    ax.set_title('Cumulative Distribution', fontsize=12, fontweight='bold')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"Visualization saved to {output_file}")
    plt.close()


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Visualize benchmark results')
    parser.add_argument('--baseline', type=str, required=True)
    parser.add_argument('--istio', type=str, required=True)
    parser.add_argument('--output', type=str, default='results/comparison.png')
    
    args = parser.parse_args()
    
    plot_latency_distribution(args.baseline, args.istio, args.output)
