"""
Service C: Storage Service
I/O simulation with in-memory storage
"""

from flask import Flask, request, jsonify
import time
import random
from prometheus_client import Counter, Histogram, generate_latest

app = Flask(__name__)

# In-memory storage
storage = []

REQUEST_COUNT = Counter('service_c_requests_total', 'Total requests', ['endpoint', 'status'])
REQUEST_LATENCY = Histogram('service_c_request_duration_seconds', 'Request latency', ['endpoint'])

@app.route('/health')
def health():
    return jsonify({'status': 'healthy', 'service': 'service-c', 'stored_items': len(storage)})

@app.route('/store', methods=['POST'])
def store():
    """Store data with I/O simulation"""
    start_time = time.time()
    
    try:
        data = request.get_json()
        
        # Simulate I/O delay
        time.sleep(random.uniform(0.005, 0.02))
        
        storage.append(data)
        
        latency = time.time() - start_time
        REQUEST_LATENCY.labels('store').observe(latency)
        REQUEST_COUNT.labels('store', 'success').inc()
        
        return jsonify({
            'stored': True,
            'latency': latency,
            'total_items': len(storage)
        })
    
    except Exception as e:
        REQUEST_COUNT.labels('store', 'error').inc()
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/metrics')
def metrics():
    return generate_latest()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5002)

