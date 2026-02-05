# Comprehensive benchmark script

set -e

echo "==================================================="
echo "Microservices Performance Benchmark"
echo "==================================================="

# Configuration
BASELINE_URL="http://$(kubectl get svc service-a-baseline -o jsonpath='{.status.loadBalancer.ingress[0].ip}'):5000"
ISTIO_URL="http://$(kubectl get svc service-a-istio -o jsonpath='{.status.loadBalancer.ingress[0].ip}'):5000"

RESULTS_DIR="results/$(date +%Y%m%d_%H%M%S)"
mkdir -p "$RESULTS_DIR"

# Workloads to test
declare -a WORKLOADS=("constant" "burst" "ramp")

echo "Results will be saved to: $RESULTS_DIR"
echo ""

# Test baseline configuration
echo "Testing BASELINE configuration..."
echo "---------------------------------------------------"

for workload in "${WORKLOADS[@]}"; do
    echo "Running $workload workload..."
    
    if [ "$workload" == "constant" ]; then
        python -m benchmark.load_generator \
            --url "$BASELINE_URL" \
            --workload constant \
            --rps 50 \
            --duration 300 \
            --output "$RESULTS_DIR/baseline_${workload}.json"
    
    elif [ "$workload" == "burst" ]; then
        python -m benchmark.load_generator \
            --url "$BASELINE_URL" \
            --workload burst \
            --burst-size 100 \
            --burst-interval 10 \
            --num-bursts 20 \
            --output "$RESULTS_DIR/baseline_${workload}.json"
    
    elif [ "$workload" == "ramp" ]; then
        python -m benchmark.load_generator \
            --url "$BASELINE_URL" \
            --workload ramp \
            --start-rps 10 \
            --end-rps 200 \
            --duration 600 \
            --output "$RESULTS_DIR/baseline_${workload}.json"
    fi
    
    echo "Waiting 60s before next test..."
    sleep 60
done

echo ""
echo "Testing ISTIO configuration..."
echo "---------------------------------------------------"

for workload in "${WORKLOADS[@]}"; do
    echo "Running $workload workload..."
    
    if [ "$workload" == "constant" ]; then
        python -m benchmark.load_generator \
            --url "$ISTIO_URL" \
            --workload constant \
            --rps 50 \
            --duration 300 \
            --output "$RESULTS_DIR/istio_${workload}.json"
    
    elif [ "$workload" == "burst" ]; then
        python -m benchmark.load_generator \
            --url "$ISTIO_URL" \
            --workload burst \
            --burst-size 100 \
            --burst-interval 10 \
            --num-bursts 20 \
            --output "$RESULTS_DIR/istio_${workload}.json"
    
    elif [ "$workload" == "ramp" ]; then
        python -m benchmark.load_generator \
            --url "$ISTIO_URL" \
            --workload ramp \
            --start-rps 10 \
            --end-rps 200 \
            --duration 600 \
            --output "$RESULTS_DIR/istio_${workload}.json"
    fi
    
    echo "Waiting 60s before next test..."
    sleep 60
done

echo ""
echo "Analyzing results..."
echo "---------------------------------------------------"

# Analyze each workload
for workload in "${WORKLOADS[@]}"; do
    echo "Analyzing $workload..."
    
    python -m benchmark.analyzer \
        --baseline "$RESULTS_DIR/baseline_${workload}.json" \
        --istio "$RESULTS_DIR/istio_${workload}.json" \
        --output "$RESULTS_DIR/comparison_${workload}.json"
    
    python -m benchmark.visualizer \
        --baseline "$RESULTS_DIR/baseline_${workload}.json" \
        --istio "$RESULTS_DIR/istio_${workload}.json" \
        --output "$RESULTS_DIR/comparison_${workload}.png"
done

echo ""
echo "==================================================="
echo "Benchmark complete!"
echo "Results saved to: $RESULTS_DIR"
echo "==================================================="
```

