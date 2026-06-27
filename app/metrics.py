from prometheus_client import Counter, Histogram, Gauge, Summary
import psutil
import time

# Request metrics
REQUEST_COUNT = Counter(
    'app_requests_total',
    'Total number of requests',
    ['method', 'endpoint', 'status']
)

REQUEST_DURATION = Histogram(
    'app_request_duration_seconds',
    'Request duration in seconds',
    ['method', 'endpoint']
)

REQUEST_IN_PROGRESS = Gauge(
    'app_requests_in_progress',
    'Number of requests in progress',
    ['method', 'endpoint']
)

# Application metrics
ACTIVE_CONNECTIONS = Gauge(
    'app_active_connections',
    'Number of active connections'
)

ERROR_COUNT = Counter(
    'app_errors_total',
    'Total number of errors',
    ['error_type']
)

# System metrics
CPU_USAGE = Gauge(
    'system_cpu_usage_percent',
    'CPU usage percentage'
)

MEMORY_USAGE = Gauge(
    'system_memory_usage_percent',
    'Memory usage percentage'
)

DISK_USAGE = Gauge(
    'system_disk_usage_percent',
    'Disk usage percentage',
    ['mount_point']
)

NETWORK_BYTES_SENT = Counter(
    'system_network_bytes_sent_total',
    'Total bytes sent over network'
)

NETWORK_BYTES_RECV = Counter(
    'system_network_bytes_recv_total',
    'Total bytes received over network'
)

# Business metrics
DATA_POINTS_PROCESSED = Counter(
    'app_data_points_processed_total',
    'Total number of data points processed'
)

PROCESSING_TIME = Summary(
    'app_processing_time_seconds',
    'Time spent processing data'
)

QUEUE_LENGTH = Gauge(
    'app_queue_length',
    'Number of items in processing queue'
)

SUCCESS_RATE = Gauge(
    'app_success_rate_percent',
    'Success rate percentage'
)

def update_system_metrics():
    """Update system metrics from psutil"""
    # CPU usage
    CPU_USAGE.set(psutil.cpu_percent(interval=1))
    
    # Memory usage
    memory = psutil.virtual_memory()
    MEMORY_USAGE.set(memory.percent)
    
    # Disk usage
    disk = psutil.disk_usage('/')
    DISK_USAGE.labels(mount_point='/').set(disk.percent)
    
    # Network I/O
    net_io = psutil.net_io_counters()
    NETWORK_BYTES_SENT.inc(net_io.bytes_sent)
    NETWORK_BYTES_RECV.inc(net_io.bytes_recv)

def track_request(method, endpoint, status_code):
    """Track request metrics"""
    REQUEST_COUNT.labels(method=method, endpoint=endpoint, status=status_code).inc()

def measure_duration(method, endpoint):
    """Context manager to measure request duration"""
    class DurationTracker:
        def __enter__(self):
            self.start_time = time.time()
            REQUEST_IN_PROGRESS.labels(method=method, endpoint=endpoint).inc()
            return self
        
        def __exit__(self, exc_type, exc_val, exc_tb):
            duration = time.time() - self.start_time
            REQUEST_DURATION.labels(method=method, endpoint=endpoint).observe(duration)
            REQUEST_IN_PROGRESS.labels(method=method, endpoint=endpoint).dec()
    
    return DurationTracker()
