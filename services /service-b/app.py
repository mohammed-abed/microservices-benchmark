"""
Service B: Compute Service
CPU-intensive processing simulation
"""

from flask import Flask, request, jsonify
import time
import random
from prometheus_client import Counter, Histogram, generate_latest

app = Flask(__name__)

REQUEST_COUNT = Counter('service_b_requests_total', 'Total requests', ['endpoint', 'status'])
REQUEST_LATENCY = Histogram('service_b_request_duration_seconds', 'Request latency', ['endpoint'])

@app.route('/health')
def health():
    return jsonify({'status': 'healthy', 'service': 'service-b'})

@app.route('/compute', methods=['POST'])
def compute():
    """Simulate CPU-intensive computation"""
    start_time = time.time()
    
    try:
        data = request.get_json()
        iterations = data.get('iterations', 1000)
        
        # Simulate work
        result = sum(i**2 for i in range(int(iterations)))
        
        # Add jitter
        time.sleep(random.uniform(0.01, 0.05))
        
        latency = time.time() - start_time
        REQUEST_LATENCY.labels('compute').observe(latency)
        REQUEST_COUNT.labels('compute', 'success').inc()
        
        return jsonify({
            'result': result,
            'latency': latency,
            'iterations': iterations
        })
    
    except Exception as e:
        REQUEST_COUNT.labels('compute', 'error').inc()
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/metrics')
def metrics():
    return generate_latest()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001)
```

**services/service-b/Dockerfile**
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

EXPOSE 5001

CMD ["gunicorn", "--bind", "0.0.0.0:5001", "--workers", "4", "--timeout", "30", "app:app"]

