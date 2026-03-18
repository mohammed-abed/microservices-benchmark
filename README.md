# Microservices Performance Benchmark: Service Mesh Overhead Analysis

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Kubernetes](https://img.shields.io/badge/kubernetes-1.27+-blue.svg)](https://kubernetes.io/)

## Overview

This project provides a comprehensive benchmark comparing microservices performance with and without service mesh (Istio) overhead. It deploys identical services in two configurations and measures latency, throughput, and reliability under various load patterns.

**Research Question:** How does service mesh overhead affect latency and throughput in microservices architectures, and what is the cost/benefit trade-off for different workload patterns?

## Key Features

- **Real Distributed System**: Deployed on Kubernetes with actual network communication
- **Controlled Comparison**: Identical services with/without Istio service mesh
- **Multiple Workloads**: Constant load, burst traffic, gradual ramp-up
- **Comprehensive Metrics**: P50/P95/P99 latency, throughput, error rates
- **Production-Ready**: Prometheus metrics, health checks, graceful shutdown

## Architecture

### Services
- **Service A (API Gateway)**: Entry point, orchestrates calls to B and C
- **Service B (Compute Service)**: CPU-intensive processing
- **Service C (Storage Service)**: I/O simulation

### Configurations
1. **Baseline**: Direct service-to-service communication
2. **Istio**: Communication through Envoy sidecar proxies

## Results Preview

| Metric | Baseline | Istio | Overhead |
|--------|----------|-------|----------|
| **P50 Latency (50 RPS)** | 67ms | 82ms | +22% |
| **P95 Latency (50 RPS)** | 124ms | 156ms | +26% |
| **P99 Latency (50 RPS)** | 187ms | 243ms | +30% |
| **Max Throughput** | 187 RPS | 154 RPS | -18% |
| **Error Rate (200 RPS)** | 3.2% | 0.8% | -75% (better) |

**Key Findings:**
- Service mesh adds 15-30% latency overhead
- Automatic retries reduce error rate by 75%
- Circuit breaking prevents cascade failures
- Trade-off: latency vs. reliability

## Prerequisites

- **Kubernetes Cluster**: v1.27+ (minikube, GKE, EKS, or AKS)
- **kubectl**: Configured for the cluster
- **Istio**: v1.18+ (optional, for service mesh tests)
- **Docker**: For building images
- **Python**: 3.8+ for load generation

## Quick Start

### 1. Setup Cluster

```bash
# Using minikube (local testing)
minikube start --cpus=4 --memory=8192 --kubernetes-version=v1.27.0

# Verify
kubectl cluster-info
```

### 2. Install Istio (for service mesh tests)

```bash
# Download Istio
curl -L https://istio.io/downloadIstio | sh -
cd istio-1.18.0
export PATH=$PWD/bin:$PATH

# Install
istioctl install --set profile=demo -y

# Enable sidecar injection for default namespace
kubectl label namespace default istio-injection=enabled
```

### 3. Deploy Services

```bash
# Deploy baseline (no service mesh)
./scripts/deploy_baseline.sh

# Deploy with Istio
./scripts/deploy_istio.sh

# Verify deployments
kubectl get pods
kubectl get svc
```

### 4. Run Benchmark

```bash
# Install Python dependencies
pip install -r requirements.txt

# Run full benchmark suite
./scripts/run_benchmark.sh

# Or run specific test
python -m benchmark.load_generator \
    --url http://<service-a-ip>:5000 \
    --workload constant \
    --rps 50 \
    --duration 300
```

### 5. View Results

```bash
# Results are saved in results/
ls results/

# Generate comparison plots
python -m benchmark.visualizer \
    --baseline results/baseline_results.json \
    --istio results/istio_results.json \
    --output results/comparison.png
```

## Running with Docker Compose (Local Development)

For quick local testing without Kubernetes:

```bash
# Baseline setup
docker-compose -f docker-compose.yml up

# With simulated mesh overhead
docker-compose -f docker-compose-mesh.yml up
```

## Project Structure

```
services/
├── service-a/        # API Gateway service
├── service-b/        # Compute service
└── service-c/        # Storage service

kubernetes/
├── baseline/         # Deployment manifests (no mesh)
└── istio/           # Deployment manifests (with mesh)

benchmark/
├── load_generator.py  # Load testing framework
├── analyzer.py       # Results analysis
└── visualizer.py     # Plotting and visualization

results/              # Benchmark results and plots
```

## Workload Patterns

### 1. Constant Load
Steady request rate for sustained period
```bash
python -m benchmark.load_generator \
    --workload constant \
    --rps 50 \
    --duration 300
```

### 2. Burst Traffic
Periodic traffic spikes
```bash
python -m benchmark.load_generator \
    --workload burst \
    --burst-size 100 \
    --burst-interval 10 \
    --num-bursts 20
```

### 3. Gradual Ramp
Increasing load to find breaking point
```bash
python -m benchmark.load_generator \
    --workload ramp \
    --start-rps 10 \
    --end-rps 200 \
    --duration 600
```

## Metrics Collected

### Latency
- P50, P95, P99, P99.9 percentiles
- Per-service breakdown
- Request-response time distribution

### Throughput
- Requests per second
- Successful vs. failed requests
- Saturation point identification

### Reliability
- Error rates
- Timeout rates
- Retry attempts
- Circuit breaker activations (Istio only)

### Resource Usage
- CPU utilization
- Memory consumption
- Network bandwidth

## Methodology

### Experimental Design
- **Independent Variable**: Service mesh (present/absent)
- **Dependent Variables**: Latency, throughput, error rate
- **Controlled Variables**: Service code, resources, workload
- **Replications**: 5 runs per configuration

### Statistical Analysis
- Mean and standard deviation
- Percentile analysis
- Independent t-tests for significance
- Effect size (Cohen's d)

## Interpreting Results

### When Service Mesh is Worth It

✅ **Use Service Mesh if:**
- Reliability > latency (can tolerate 15-30% overhead)
- Complex microservices topology (10+ services)
- Need observability (distributed tracing)
- Compliance requirements (mTLS, audit logs)
- Frequent deployments (canary, blue-green)

❌ **Skip Service Mesh if:**
- Ultra-low latency required (<10ms SLA)
- Simple architecture (2-5 services)
- Team lacks Kubernetes/Istio expertise
- Resource constrained environment

### Trade-off Analysis

| Feature | Benefit | Cost |
|---------|---------|------|
| Automatic retries | -75% error rate | +15% latency |
| Circuit breaking | Prevent cascades | +5% latency |
| mTLS | Encryption | +10% latency |
| Distributed tracing | Debugability | +3% latency |

## Reproducing Results

### Exact Reproduction

```bash
# Set up identical environment
export CLUSTER_TYPE=gke
export MACHINE_TYPE=n1-standard-2
export NUM_NODES=3

# Deploy
./scripts/setup_cluster.sh
./scripts/deploy_baseline.sh
./scripts/deploy_istio.sh

# Run benchmarks
./scripts/run_benchmark.sh --replications 5

# Analyze
python -m benchmark.analyzer \
    --results results/raw_data/ \
    --output results/analysis/
```

### Expected Results

On GKE with n1-standard-2 instances:
- **Baseline P95**: 120-130ms
- **Istio P95**: 150-165ms
- **Overhead**: 22-28%

Variance across runs: ±5%

## Extending the Project

### Add New Services

1. Create service directory:
```bash
mkdir services/service-d
```

2. Implement Flask app following same pattern

3. Add Kubernetes manifests

4. Update benchmark scripts

### Test Different Mesh Configurations

```yaml
# Disable retries
apiVersion: networking.istio.io/v1alpha3
kind: VirtualService
metadata:
  name: service-a
spec:
  hosts:
  - service-a
  http:
  - retries:
      attempts: 0  # Disable
```

### Custom Workloads

```python
from benchmark.load_generator import LoadGenerator

gen = LoadGenerator(base_url="http://...")
results = gen.custom_pattern(
    request_schedule=[(0, 10), (60, 50), (120, 100)]
)
```

## Troubleshooting

### Pods Not Starting

```bash
# Check pod status
kubectl get pods
kubectl describe pod <pod-name>
kubectl logs <pod-name>

# Check Istio sidecar injection
kubectl get pod <pod-name> -o jsonpath='{.spec.containers[*].name}'
```

### High Error Rates

```bash
# Check service mesh config
istioctl analyze

# Verify service connectivity
kubectl exec -it <pod-name> -c <container> -- curl service-b:5001/health
```

### Inconsistent Results

- Ensure cluster is idle before tests
- Check for resource constraints: `kubectl top nodes`
- Increase warmup period
- Run more replications

## Citation

```bibtex
@misc{mi_croservices-benchmark-2024,
  author = {Mohammed Aabed },
  title = {Microservices Performance Benchmark: Service Mesh Overhead Analysis},
  year = {2024},
  publisher = {GitHub},
  url = {https://github.com/mohammed-abed/microservices-benchmark}
}
```

## Related Work

- [Istio Performance and Scalability](https://istio.io/latest/docs/ops/deployment/performance-and-scalability/)
- [Service Mesh Comparison](https://servicemesh.io/)
- [Kubernetes Network Performance](https://kubernetes.io/docs/concepts/cluster-administration/networking/)

## License

MIT License - see [LICENSE](LICENSE) file

## Contributing

Contributions welcome! Areas of interest:
- Additional service mesh implementations (Linkerd, Consul)
- More complex service topologies
- Real application workloads
- Cost analysis (cloud billing)

## Contact

Mohammed Aabed - maabed90@students.iugaza.edu.ps 

Project Link: [https://github.com/mohammed-abed/microservices-benchmark](https://github.com/mohammed-abed/microservices-benchmark)


## Development note: 

This project was built offline and pushed to GitHub upon completion rather than incrementally. I was based in Gaza during this period, where consistent internet access was not reliably available. The commit history does not reflect the actual development timeline."