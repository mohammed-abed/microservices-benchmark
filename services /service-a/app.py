"""
Service A: API Gateway
Orchestrates calls to Service B and C
"""

from flask import Flask, request, jsonify
import requests
import time
import os
from prometheus_client import Counter, Histogram, generate_latest

app = Flask(__name__)

# Environment configuration
SERVICE_B_URL = os.getenv('SERVICE_B_URL', 'http://service-b:5001')
SERVICE_C_URL = os.getenv('SERVICE_C_URL', 'http://service-c:5002')

# Prometheus metrics
REQUEST_COUNT = Counter('service_a_requests_total', 'Total requests', ['endpoint', 'status'])
REQUEST_LATENCY = Histogram('service_a_request_duration_seconds', 'Request latency', ['endpoint'])

@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'service': 'service-a'})

@app.route('/api/process', methods=['POST'])
def process():
    """Main processing endpoint"""
    start_time = time.time()
    
    try:
        data = request.get_json()
        
        # Call Service B (compute)
        b_response = requests.post(
            f'{SERVICE_B_URL}/compute',
            json=data,
            timeout=5
        )
        b_response.raise_for_status()
        b_data = b_response.json()
        
        # Call Service C (store)
        c_response = requests.post(
            f'{SERVICE_C_URL}/store',
            json={'result': b_data['result']},
            timeout=5
        )
        c_response.raise_for_status()
        c_data = c_response.json()
        
        # Record metrics
        latency = time.time() - start_time
        REQUEST_LATENCY.labels('process').observe(latency)
        REQUEST_COUNT.labels('process', 'success').inc()
        
        return jsonify({
            'status': 'success',
            'latency': latency,
            'b_latency': b_data.get('latency', 0),
            'c_latency': c_data.get('latency', 0),
            'result': c_data
        })
    
    except requests.exceptions.Timeout:
        REQUEST_COUNT.labels('process', 'timeout').inc()
        return jsonify({'status': 'error', 'message': 'Service timeout'}), 504
    
    except Exception as e:
        REQUEST_COUNT.labels('process', 'error').inc()
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/metrics')
def metrics():
    """Prometheus metrics endpoint"""
    return generate_latest()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
```

**services/service-a/Dockerfile**
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

EXPOSE 5000

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "4", "--timeout", "30", "app:app"]
```

**services/service-a/requirements.txt**
```txt
Flask==2.3.0
requests==2.31.0
gunicorn==21.2.0
prometheus-client==0.17.0

