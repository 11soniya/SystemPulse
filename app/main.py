from flask import Flask, jsonify, request
from prometheus_client import make_wsgi_app, generate_latest, CONTENT_TYPE_LATEST
from werkzeug.middleware.dispatcher import DispatcherMiddleware
from werkzeug.serving import run_simple
import time
import random
import threading
import psutil
from app.config import Config
from app.metrics import (
    update_system_metrics, track_request, measure_duration,
    ACTIVE_CONNECTIONS, ERROR_COUNT, DATA_POINTS_PROCESSED,
    PROCESSING_TIME, QUEUE_LENGTH, SUCCESS_RATE
)

app = Flask(__name__)
app.config.from_object(Config)

# Add prometheus wsgi middleware to route /metrics requests
app.wsgi_app = DispatcherMiddleware(app.wsgi_app, {
    '/metrics': make_wsgi_app()
})

# Simulated queue
processing_queue = []
processed_count = 0
success_count = 0

def update_metrics_background():
    """Background thread to update system metrics"""
    while True:
        try:
            update_system_metrics()
            
            # Update business metrics
            QUEUE_LENGTH.set(len(processing_queue))
            if processed_count > 0:
                SUCCESS_RATE.set((success_count / processed_count) * 100)
        except Exception as e:
            ERROR_COUNT.labels(error_type='metrics_update').inc()
        
        time.sleep(5)

# Start background metrics updater
metrics_thread = threading.Thread(target=update_metrics_background, daemon=True)
metrics_thread.start()

@app.before_request
def before_request():
    """Track active connections"""
    ACTIVE_CONNECTIONS.inc()

@app.after_request
def after_request(response):
    """Track requests and connections"""
    ACTIVE_CONNECTIONS.dec()
    track_request(request.method, request.path, response.status_code)
    return response

@app.route('/')
def index():
    """Main endpoint"""
    with measure_duration(request.method, '/'):
        return jsonify({
            'service': 'monitoring-app',
            'status': 'running',
            'version': '1.0.0',
            'metrics_endpoint': '/metrics',
            'health_endpoint': '/health'
        })

@app.route('/health')
def health():
    """Health check endpoint"""
    with measure_duration(request.method, '/health'):
        cpu_percent = psutil.cpu_percent(interval=0.1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        health_status = {
            'status': 'healthy',
            'timestamp': time.time(),
            'system': {
                'cpu_percent': cpu_percent,
                'memory_percent': memory.percent,
                'disk_percent': disk.percent
            },
            'application': {
                'active_connections': ACTIVE_CONNECTIONS._value.get(),
                'queue_length': len(processing_queue),
                'processed_count': processed_count,
                'success_rate': (success_count / processed_count * 100) if processed_count > 0 else 100
            }
        }
        
        # Determine overall health
        if cpu_percent > Config.CPU_CRITICAL_THRESHOLD or \
           memory.percent > Config.MEMORY_CRITICAL_THRESHOLD or \
           disk.percent > 95:
            health_status['status'] = 'unhealthy'
            return jsonify(health_status), 503
        elif cpu_percent > Config.CPU_WARNING_THRESHOLD or \
             memory.percent > Config.MEMORY_WARNING_THRESHOLD or \
             disk.percent > 85:
            health_status['status'] = 'degraded'
        
        return jsonify(health_status)

@app.route('/api/data', methods=['POST'])
def process_data():
    """Simulate data processing"""
    global processed_count, success_count
    
    with measure_duration(request.method, '/api/data'):
        try:
            data = request.get_json()
            
            if not data:
                ERROR_COUNT.labels(error_type='invalid_data').inc()
                return jsonify({'error': 'No data provided'}), 400
            
            # Add to processing queue
            processing_queue.append(data)
            
            # Simulate processing with timing
            with PROCESSING_TIME.time():
                time.sleep(random.uniform(0.01, 0.05))
                
                # Simulate 95% success rate
                if random.random() < 0.95:
                    DATA_POINTS_PROCESSED.inc()
                    processed_count += 1
                    success_count += 1
                    
                    # Remove from queue
                    if processing_queue:
                        processing_queue.pop(0)
                    
                    return jsonify({
                        'status': 'success',
                        'processed': True,
                        'queue_length': len(processing_queue)
                    })
                else:
                    ERROR_COUNT.labels(error_type='processing_failure').inc()
                    processed_count += 1
                    
                    # Remove from queue even on failure
                    if processing_queue:
                        processing_queue.pop(0)
                    
                    return jsonify({
                        'status': 'error',
                        'message': 'Processing failed',
                        'queue_length': len(processing_queue)
                    }), 500
        
        except Exception as e:
            ERROR_COUNT.labels(error_type='exception').inc()
            return jsonify({'error': str(e)}), 500

@app.route('/api/load', methods=['GET'])
def get_load():
    """Get current system load"""
    with measure_duration(request.method, '/api/load'):
        return jsonify({
            'cpu_percent': psutil.cpu_percent(interval=0.1),
            'memory_percent': psutil.virtual_memory().percent,
            'disk_percent': psutil.disk_usage('/').percent,
            'load_average': psutil.getloadavg(),
            'active_connections': ACTIVE_CONNECTIONS._value.get(),
            'queue_length': len(processing_queue)
        })

@app.route('/api/simulate/cpu-spike', methods=['POST'])
def simulate_cpu_spike():
    """Simulate CPU spike for testing"""
    with measure_duration(request.method, '/api/simulate/cpu-spike'):
        def cpu_intensive_task():
            end_time = time.time() + 10  # Run for 10 seconds
            while time.time() < end_time:
                _ = sum(i**2 for i in range(1000))
        
        thread = threading.Thread(target=cpu_intensive_task)
        thread.start()
        
        return jsonify({
            'status': 'started',
            'message': 'CPU spike simulation started for 10 seconds'
        })

@app.route('/api/simulate/memory-leak', methods=['POST'])
def simulate_memory_leak():
    """Simulate memory leak for testing"""
    with measure_duration(request.method, '/api/simulate/memory-leak'):
        # Allocate 100MB
        leak_data = []
        for _ in range(100):
            leak_data.append(' ' * (1024 * 1024))
        
        return jsonify({
            'status': 'started',
            'message': 'Memory leak simulation started (100MB allocated)'
        })

@app.errorhandler(404)
def not_found(error):
    ERROR_COUNT.labels(error_type='404').inc()
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    ERROR_COUNT.labels(error_type='500').inc()
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    app.run(
        host=Config.HOST,
        port=Config.PORT,
        debug=Config.DEBUG
    )
